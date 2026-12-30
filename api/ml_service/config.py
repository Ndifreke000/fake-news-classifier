"""Settings for the prediction service."""
import os

API_HOST = os.getenv("API_HOST", "0.0.0.0")
# Hugging Face sets PORT.
API_PORT = int(os.getenv("PORT", os.getenv("API_PORT", "8000")))

# Pages allowed to call the service, separated by commas. Pages on this computer
# are always allowed, on any port.
CORS_ORIGINS = [o for o in os.getenv("CORS_ORIGINS", "").split(",") if o]
LOCAL_PAGES = r"http://(localhost|127\.0\.0\.1):\d+"

# Characters. The web page uses the same limits (src/lib/api/misinformation.ts).
MIN_TEXT_LENGTH = 10
MAX_TEXT_LENGTH = 50_000
MAX_BATCH = 100
