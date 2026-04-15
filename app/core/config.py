import os

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "AIzaSyBKD1J6rw_L4_5Lsdc3OmrFYIu-3SpYlHk")
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Gemini Models
PRIMARY_MODEL = "gemini-3-flash-preview"
FALLBACK_MODEL = "gemini-2.5-flash"
EXTRACTION_MODEL = "gemini-3-flash-preview"

TOP_K = 3
SIMILARITY_THRESHOLD = 1.5
