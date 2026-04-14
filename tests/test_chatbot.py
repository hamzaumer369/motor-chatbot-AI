"""
Example test cases for the ChatbotEngine
Run with: python -m pytest tests/
"""
import unittest
import json
import os
from src.chatbot import ChatbotEngine


class TestChatbotEngine(unittest.TestCase):
    """Test suite for ChatbotEngine"""

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures (runs once before all tests)"""
        cls.data_file = "data/data.json"
        cls.engine = ChatbotEngine(cls.data_file, debug=False)
        cls.engine.load_data()
        cls.engine.build_model()

    def test_data_loading(self):
        """Test that data loads correctly"""
        self.assertGreater(len(self.engine.troubleshooting_data), 0)
        self.assertEqual(len(self.engine.troubleshooting_data), 3)

    def test_model_built(self):
        """Test that TF-IDF model is built"""
        self.assertIsNotNone(self.engine.vectorizer)
        self.assertIsNotNone(self.engine.problem_matrix)

    def test_text_normalization(self):
        """Test text normalization with synonym injection"""
        # Test basic normalization
        result = ChatbotEngine._normalize_text("Motor Overheating!")
        self.assertIn("motor", result)
        self.assertIn("overheat", result)

    def test_overheating_match(self):
        """Test matching for overheating problem"""
        best_match, score = self.engine.find_best_match("motor heat up")
        self.assertEqual(best_match.get("problem"), "motor overheating")
        self.assertGreater(score, 0.0)

    def test_noise_match(self):
        """Test matching for noise problem"""
        best_match, score = self.engine.find_best_match("weird noise from motor")
        self.assertEqual(best_match.get("problem"), "strange noise")
        self.assertGreater(score, 0.0)

    def test_starting_match(self):
        """Test matching for starting problem"""
        best_match, score = self.engine.find_best_match("won't start")
        self.assertEqual(best_match.get("problem"), "motor not starting")
        self.assertGreater(score, 0.0)

    def test_synonym_recognition(self):
        """Test that synonyms are recognized"""
        # "heat up" should expand with "overheat"
        normalized = ChatbotEngine._normalize_text("heat up")
        self.assertIn("overheat", normalized)

    def test_keyword_overlap(self):
        """Test keyword overlap scoring"""
        score = ChatbotEngine._keyword_overlap_score(
            "motor overheat",
            "motor overheating temperature"
        )
        self.assertGreater(score, 0.0)
        self.assertLessEqual(score, 1.0)

    def test_empty_input(self):
        """Test handling of empty input"""
        normalized = ChatbotEngine._normalize_text("")
        self.assertEqual(normalized, "")

    def test_response_format(self):
        """Test that response has correct format"""
        best_match, score = self.engine.find_best_match("motor problem")
        self.assertIn("problem", best_match)
        self.assertIn("causes", best_match)
        self.assertIn("solutions", best_match)
        self.assertIsInstance(best_match["causes"], list)
        self.assertIsInstance(best_match["solutions"], list)


class TestChatbotNormalization(unittest.TestCase):
    """Unit tests for text normalization"""

    def test_lowercase(self):
        """Test text is lowercased"""
        result = ChatbotEngine._normalize_text("MOTOR OVERHEAT")
        self.assertTrue(result.islower())

    def test_special_chars_removed(self):
        """Test special characters are removed"""
        result = ChatbotEngine._normalize_text("motor! @#$% overheat")
        self.assertNotIn("!", result)
        self.assertNotIn("@", result)

    def test_multiple_spaces_collapsed(self):
        """Test multiple spaces are collapsed to single space"""
        result = ChatbotEngine._normalize_text("motor    overheat")
        self.assertNotIn("    ", result)


if __name__ == "__main__":
    unittest.main()
