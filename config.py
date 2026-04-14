"""
Configuration settings for the Electric Motors Chatbot API
"""
import os

# ─────────────────────────────────────────
# Paths
# ─────────────────────────────────────────
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DATA_FILE = os.path.join(DATA_DIR, "data.json")

# ─────────────────────────────────────────
# Chatbot Configuration
# ─────────────────────────────────────────
SIMILARITY_THRESHOLD = 0.1  # Min confidence score for match
DEBUG_MATCHING = True  # Enable detailed logging

# ─────────────────────────────────────────
# Flask Configuration
# ─────────────────────────────────────────
DEBUG = True
HOST = "0.0.0.0"
PORT = 5000
