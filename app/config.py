"""Environment-driven configuration. Real secrets live in a gitignored .env."""

import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:  # python-dotenv optional at import time
    pass


def _get(name, default=None):
    return os.environ.get(name, default)


# Twilio (the only credentials the company provided)
TWILIO_ACCOUNT_SID = _get("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = _get("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = _get("TWILIO_PHONE_NUMBER", "+18604671351")

# Public URL of this server (ngrok), used to build the <Stream> websocket URL.
PUBLIC_BASE_URL = _get("PUBLIC_BASE_URL", "")

# Conversation defaults
DEFAULT_LANGUAGE = _get("DEFAULT_LANGUAGE", "en")

# Speech-to-text (Pipecat voice path)
WHISPER_MODEL = _get("WHISPER_MODEL", "small")        # tiny|base|small|medium|large-v3
WHISPER_DEVICE = _get("WHISPER_DEVICE", "cpu")        # cpu|cuda
WHISPER_COMPUTE = _get("WHISPER_COMPUTE", "int8")     # int8|float16

# LLM brain (Gemini). When GEMINI_API_KEY is set and BRAIN != 'rule', the bot uses
# Gemini for the conversation; otherwise it uses the deterministic rule engine.
GEMINI_API_KEY = _get("GEMINI_API_KEY", "")
GEMINI_MODEL = _get("GEMINI_MODEL", "gemini-1.5-flash")
BRAIN = _get("BRAIN", "gemini")   # 'gemini' (default, needs key) or 'rule'

# Server
PORT = int(_get("PORT", "8080"))

# Where transcripts are written
SESSIONS_DIR = _get("SESSIONS_DIR", "sessions")

# Twilio <Say> voices + recognition language codes for the fallback path.
TWILIO_LANG = {
    "en": {"code": "en-IN", "voice": "Google.en-IN-Standard-A"},
    "hi": {"code": "hi-IN", "voice": "Google.hi-IN-Standard-A"},
    "mr": {"code": "mr-IN", "voice": "Google.mr-IN-Standard-A"},
    "ta": {"code": "ta-IN", "voice": "Google.ta-IN-Standard-A"},
    "kn": {"code": "kn-IN", "voice": "Google.kn-IN-Standard-A"},
}

# edge-tts neural voices for the Pipecat path.
EDGE_TTS_VOICE = {
    "en": "en-IN-NeerjaNeural",
    "hi": "hi-IN-SwaraNeural",
    "mr": "mr-IN-AarohiNeural",
    "ta": "ta-IN-PallaviNeural",
    "kn": "kn-IN-SapnaNeural",
}
