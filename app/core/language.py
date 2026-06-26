"""Offline language detection from text (no API, no model).

Used by the CLI simulator and the Twilio <Gather>/<Say> fallback. In the primary
Pipecat pipeline, Whisper auto-detects the spoken language from audio, but this
text-based detector is the safety net and lets the whole flow be unit-tested.

Strategy:
  1. Native scripts are decisive: Tamil and Kannada have unique Unicode blocks.
     Devanagari is shared by Hindi and Marathi, so it is split with a small
     Marathi-marker word list.
  2. If the text is Latin (e.g. a romanized answer from an English recognizer),
     fall back to romanized keyword lists per language.
  3. Otherwise return the provided fallback language.
"""

# Unicode ranges
_TAMIL = (0x0B80, 0x0BFF)
_KANNADA = (0x0C80, 0x0CFF)
_DEVANAGARI = (0x0900, 0x097F)

# Marathi-specific Devanagari words (distinguish from Hindi, which shares the script)
_MARATHI_MARKERS = {
    "आहे", "आहेत", "मला", "तुम्ही", "नाही", "माझं", "माझे", "काय", "होय",
    "नमस्कार", "पाहिजे", "किती", "कसा", "आम्ही", "तुमचे", "ज्येष्ठ",
}

# Romanized keyword hints for Latin-script input
_ROMAN = {
    "hi": {"mujhe", "chahiye", "hai", "nahi", "naam", "mera", "haan", "kitna",
           "aap", "bima", "swasthya", "paisa", "umar", "saal"},
    "mr": {"mala", "ahe", "tumhi", "nahi", "maza", "majha", "kasa", "hoy",
           "kiti", "pahije", "namaskar", "varsh"},
    "ta": {"enakku", "venum", "illai", "vanakkam", "peyar", "evlo", "aam",
           "enna", "vayasu", "kudumbam"},
    "kn": {"nanage", "beku", "illa", "namaskara", "hesaru", "eshtu", "howdu",
           "enu", "vayasu", "kutumba"},
}


def _in(cp: int, rng) -> bool:
    return rng[0] <= cp <= rng[1]


def detect(text: str, fallback: str = "en") -> str:
    """Detect one of en/hi/mr/ta/kn from `text`."""
    if not text or not text.strip():
        return fallback

    has_tamil = has_kannada = has_deva = has_latin = False
    for ch in text:
        cp = ord(ch)
        if _in(cp, _TAMIL):
            has_tamil = True
        elif _in(cp, _KANNADA):
            has_kannada = True
        elif _in(cp, _DEVANAGARI):
            has_deva = True
        elif ("a" <= ch.lower() <= "z"):
            has_latin = True

    if has_tamil:
        return "ta"
    if has_kannada:
        return "kn"
    if has_deva:
        # Hindi vs Marathi: look for Marathi marker words
        words = set(text.replace("?", " ").replace(".", " ").split())
        return "mr" if words & _MARATHI_MARKERS else "hi"

    if has_latin:
        words = {w.strip(".,!?").lower() for w in text.split()}
        best_lang, best_score = "en", 0
        for lang, keys in _ROMAN.items():
            score = len(words & keys)
            if score > best_score:
                best_lang, best_score = lang, score
        return best_lang if best_score > 0 else "en"

    return fallback
