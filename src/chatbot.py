"""
Chatbot matching engine with TF-IDF + synonym-based hybrid matching
"""
import json
import os
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ─────────────────────────────────────────
# SYNONYM DICTIONARY
# ─────────────────────────────────────────
SYNONYM_DICTIONARY = {
    "overheat": ["heat", "hot", "heat up", "too hot", "high temperature", "getting hot", "heating", "overheating", "machine hot", "engine hot"],
    "not starting": ["not starting", "won't start", "no start", "won't turn on", "failed to start", "doesn't start", "startup issue", "won't run"],
    "vibration": ["vibration", "shaking", "vibrating", "trembling", "shaky", "wobbling", "oscillation"],
    "noise": ["noise", "sound", "weird sound", "strange sound", "loud", "squeaking", "grinding", "rumbling"],
    "power": ["power", "electrical", "voltage", "current", "supply"],
    "bearing": ["bearing", "bearings", "worn", "worn out", "damaged"],
}

# ─────────────────────────────────────────
# NORMALIZATION PATTERNS
# ─────────────────────────────────────────
NORMALIZATION_PATTERNS = {
    r"\bheat up\b": "overheat",
    r"\boverheating\b": "overheat",
    r"\btoo hot\b": "overheat",
    r"\bgetting hot\b": "overheat",
    r"\bheat issue\b": "overheat",
    r"\bhot issue\b": "overheat",
    r"\bmotor heat\b": "overheat",
    r"\bmachine overheating\b": "overheat",
    r"\bengine getting hot\b": "overheat",
    r"\bdoesn't start\b": "not starting",
    r"\bdoes not start\b": "not starting",
    r"\bwon't start\b": "not starting",
    r"\bwill not start\b": "not starting",
    r"\bfailed to start\b": "not starting",
    r"\bstrange vibration\b": "vibration",
    r"\bvibration issue\b": "vibration",
}


class ChatbotEngine:
    """
    Hybrid chatbot engine combining TF-IDF + keyword matching with synonym injection
    """

    def __init__(self, data_file, debug=False):
        """
        Initialize chatbot with troubleshooting data

        Args:
            data_file (str): Path to data.json file
            debug (bool): Enable debug logging
        """
        self.data_file = data_file
        self.debug = debug
        self.troubleshooting_data = []
        self.vectorizer = None
        self.problem_matrix = None
        self.corpus_texts = []

    def load_data(self):
        """Load troubleshooting data from JSON file"""
        if not os.path.exists(self.data_file):
            raise FileNotFoundError(f"'{self.data_file}' not found.")
        
        with open(self.data_file, "r") as f:
            data = json.load(f)
        
        if not isinstance(data, list) or len(data) == 0:
            raise ValueError("data.json must be a non-empty list of problem objects.")
        
        self.troubleshooting_data = data
        return data

    def build_model(self):
        """Build TF-IDF vectorizer and document matrix"""
        if not self.troubleshooting_data:
            raise ValueError("No data loaded. Call load_data() first.")
        
        self.corpus_texts = [self._document_text(record) for record in self.troubleshooting_data]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self.problem_matrix = self.vectorizer.fit_transform(self.corpus_texts)

    @staticmethod
    def _normalize_text(text):
        """
        Enhanced normalization with synonym injection
        
        1. Lowercase and clean
        2. Apply regex patterns
        3. Inject synonyms for better matching
        4. Remove extra whitespace
        """
        if not isinstance(text, str):
            return ""
        
        cleaned = text.lower()
        cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
        
        # Apply normalization patterns
        for pattern, replacement in NORMALIZATION_PATTERNS.items():
            cleaned = re.sub(pattern, replacement, cleaned)
        
        # Inject synonyms
        expanded_tokens = []
        for word in cleaned.split():
            expanded_tokens.append(word)
            for canonical, synonyms in SYNONYM_DICTIONARY.items():
                if word in synonyms:
                    expanded_tokens.append(canonical)
        
        result = " ".join(expanded_tokens)
        result = re.sub(r"\s+", " ", result).strip()
        return result

    @staticmethod
    def _document_text(record):
        """
        Combine problem + causes + solutions for richer TF-IDF vectorization
        """
        problem = record.get("problem", "")
        causes = " ".join(record.get("causes", []))
        solutions = " ".join(record.get("solutions", []))
        combined = f"{problem} {causes} {solutions}"
        return ChatbotEngine._normalize_text(combined)

    @staticmethod
    def _keyword_overlap_score(user_text, document_text):
        """
        Compare keyword overlap between user input and document
        Returns a score 0.0-1.0
        """
        user_tokens = set(user_text.split())
        if not user_tokens:
            return 0.0

        document_tokens = set(document_text.split())
        overlap = len(user_tokens & document_tokens)
        max_tokens = max(len(user_tokens), len(document_tokens))
        
        if max_tokens == 0:
            return 0.0
        
        return overlap / max_tokens

    def find_best_match(self, user_message):
        """
        Find best matching problem using hybrid TF-IDF + keyword fallback
        
        Flow:
        1. Normalize input (with synonym injection)
        2. Run TF-IDF similarity
        3. Get keyword overlap as fallback
        4. Return weighted combination (65% TF-IDF, 35% keyword)
        
        Returns:
            tuple: (best_match_dict, confidence_score)
        """
        if not self.vectorizer or self.problem_matrix is None:
            raise ValueError("Model not built. Call build_model() first.")

        normalized_input = self._normalize_text(user_message)
        user_vector = self.vectorizer.transform([normalized_input])
        tfidf_scores = cosine_similarity(user_vector, self.problem_matrix).flatten()
        keyword_scores = [
            self._keyword_overlap_score(normalized_input, doc_text) 
            for doc_text in self.corpus_texts
        ]
        
        # Weighted combination: 65% TF-IDF + 35% Keyword fallback
        combined_scores = [
            0.65 * tfidf + 0.35 * keyword 
            for tfidf, keyword in zip(tfidf_scores, keyword_scores)
        ]

        best_index = int(max(range(len(combined_scores)), key=lambda i: combined_scores[i]))
        best_score = float(combined_scores[best_index])

        if self.debug:
            best_tfidf = float(tfidf_scores[best_index])
            best_keyword = float(keyword_scores[best_index])
            print(f"[DEBUG] user_message: {user_message}")
            print(f"[DEBUG] normalized: {normalized_input}")
            print(f"[DEBUG] best_problem: {self.troubleshooting_data[best_index].get('problem')}")
            print(f"[DEBUG] tfidf={round(best_tfidf, 4)} | keyword={round(best_keyword, 4)} | combined={round(best_score, 4)}")
            print(f"[DEBUG] all_scores: {[round(x, 4) for x in combined_scores]}")

        return self.troubleshooting_data[best_index], best_score
