"""Settings for the prediction service."""
import os

API_HOST = os.getenv("API_HOST", "0.0.0.0")
# Hugging Face sets PORT.
API_PORT = int(os.getenv("PORT", os.getenv("API_PORT", "8000")))

CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:8080,http://127.0.0.1:8080,http://localhost:5173,http://localhost:4173",
).split(",")

# Characters. The web page uses the same limits (src/lib/api/misinformation.ts).
MIN_TEXT_LENGTH = 10
MAX_TEXT_LENGTH = 50_000
MAX_BATCH = 100
