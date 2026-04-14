"""
Electric Motors Troubleshooting Chatbot API
Professional Flask Application with Hybrid TF-IDF + Keyword Matching
"""
import os
from flask import Flask, render_template, jsonify

from config import BASE_DIR, DATA_FILE, DEBUG_MATCHING, DEBUG, HOST, PORT
from src.chatbot import ChatbotEngine
from src.routes.chat import set_chatbot_engine


def create_app(config=None):
    """
    Application factory for Flask app creation
    
    Args:
        config (dict): Optional configuration override
    
    Returns:
        Flask: Configured Flask application
    """
    app = Flask(__name__, 
                template_folder=os.path.join(BASE_DIR, 'templates'),
                static_folder=os.path.join(BASE_DIR, 'static'))
    
    # Load configuration
    app.config['DEBUG'] = DEBUG
    if config:
        app.config.update(config)
    
    # ─────────────────────────────────────────
    # Initialize Chatbot Engine
    # ─────────────────────────────────────────
    try:
        chatbot = ChatbotEngine(DATA_FILE, debug=DEBUG_MATCHING)
        chatbot.load_data()
        chatbot.build_model()
        print(f"✅ Loaded {len(chatbot.troubleshooting_data)} records from {DATA_FILE}")
        print("✅ TF-IDF model built successfully.")
        set_chatbot_engine(chatbot)
    except (FileNotFoundError, ValueError, Exception) as e:
        print(f"❌ Error initializing chatbot: {e}")
        chatbot = None
    
    # ─────────────────────────────────────────
    # Register Blueprints
    # ─────────────────────────────────────────
    from src.routes import api
    app.register_blueprint(api)
    
    # ─────────────────────────────────────────
    # Main Routes
    # ─────────────────────────────────────────
    @app.route("/")
    def index():
        """Serve main HTML frontend"""
        return render_template("index.html")
    
    @app.route("/health")
    def health():
        """Health check endpoint"""
        return jsonify({"status": "healthy"}), 200
    
    # ─────────────────────────────────────────
    # Error Handlers
    # ─────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Endpoint not found. Use POST /api/chat."}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed. Use POST for /api/chat."}), 405

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "Internal server error."}), 500
    
    return app


if __name__ == "__main__":
    app = create_app()
    print(f"\n🚀 Starting Electric Motors Chatbot API on {HOST}:{PORT}")
    print(f"📡 API endpoint: POST http://localhost:{PORT}/api/chat")
    print(f"🌐 Frontend: http://localhost:{PORT}\n")
    app.run(host=HOST, port=PORT, debug=DEBUG)