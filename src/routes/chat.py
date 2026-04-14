"""
Chat API routes
"""
from flask import request, jsonify
from src.routes import api
from config import SIMILARITY_THRESHOLD

# Global chatbot instance (initialized in main app)
chatbot_engine = None


def set_chatbot_engine(engine):
    """Set the global chatbot engine instance"""
    global chatbot_engine
    chatbot_engine = engine


@api.route("/chat", methods=["POST"])
def chat():
    """
    POST /api/chat
    
    Expected JSON body:
    {
        "message": "motor is overheating"
    }
    
    Returns:
    {
        "problem": "motor overheating",
        "causes": [...],
        "solutions": [...],
        "confidence": 0.85
    }
    """
    # Guard: Chatbot engine must be initialized
    if chatbot_engine is None:
        return jsonify({"error": "Chatbot engine not initialized."}), 500

    # 1. Validate Content-Type
    if not request.is_json:
        return jsonify({"error": "Invalid request. Content-Type must be 'application/json'."}), 400

    # 2. Parse JSON body
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Malformed JSON. Please send a valid JSON body."}), 400

    # 3. Validate 'message' field
    message = data.get("message")
    if message is None:
        return jsonify({"error": "Missing field: 'message' is required."}), 400
    if not isinstance(message, str):
        return jsonify({"error": "Invalid type: 'message' must be a string."}), 400
    if message.strip() == "":
        return jsonify({"error": "Invalid input: 'message' cannot be empty."}), 400

    # 4. Find best match
    try:
        best_match, score = chatbot_engine.find_best_match(message.strip())
    except Exception as e:
        return jsonify({"error": f"Matching error: {str(e)}"}), 500

    # 5. Check threshold
    if score < SIMILARITY_THRESHOLD:
        return jsonify({
            "response": "Issue not found. Please describe the problem more clearly.",
            "confidence": round(score, 4)
        }), 200

    # 6. Return matched result
    return jsonify({
        "problem":    best_match.get("problem", ""),
        "causes":     best_match.get("causes", []),
        "solutions":  best_match.get("solutions", []),
        "confidence": round(score, 4)
    }), 200
