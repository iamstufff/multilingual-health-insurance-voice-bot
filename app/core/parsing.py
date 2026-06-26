"""Extract structured details (age, family size, conditions, budget, name) from
free-form recognized speech text. Pragmatic and offline; handles digits in any
script, English/Hindi number words, and common affirmative/negative phrases.
"""

import re
import unicodedata

from .policies import HIGH_BUDGET_THRESHOLD

# English + a few Hindi/Marathi number words (recognizers often return these)
_NUM_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
    "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
    "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
    "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80,
    "ninety": 90, "hundred": 100,
    # romanized Hindi/Marathi
    "ek": 1, "do": 2, "teen": 3, "char": 4, "panch": 5, "chaar": 4, "paanch": 5,
    "das": 10, "don": 2, "char_mr": 4, "paach": 5, "saha": 6, "saat": 7, "aath": 8,
    # Devanagari (Hindi + Marathi share most number words)
    "एक": 1, "दो": 2, "दोन": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5, "पाच": 5,
    "छह": 6, "सहा": 6, "सात": 7, "आठ": 8, "नौ": 9, "नऊ": 9, "दस": 10, "दहा": 10,
    "बीस": 20, "वीस": 20, "तीस": 30, "चालीस": 40, "चाळीस": 40, "पचास": 50,
    "पन्नास": 50, "साठ": 60, "सत्तर": 70, "अस्सी": 80, "नब्बे": 90,
    # Tamil 1-10
    "ஒன்று": 1, "இரண்டு": 2, "மூன்று": 3, "நான்கு": 4, "ஐந்து": 5, "ஆறு": 6,
    "ஏழு": 7, "எட்டு": 8, "ஒன்பது": 9, "பத்து": 10,
    # Kannada 1-10
    "ಒಂದು": 1, "ಎರಡು": 2, "ಮೂರು": 3, "ನಾಲ್ಕು": 4, "ಐದು": 5, "ಆರು": 6,
    "ಏಳು": 7, "ಎಂಟು": 8, "ಒಂಬತ್ತು": 9, "ಹತ್ತು": 10,
}

_NEGATIVE = {"no", "none", "nope", "nahi", "nahin", "नहीं", "नाही", "इल्लै",
             "இல்லை", "ಇಲ್ಲ", "no one", "nobody"}
_AFFIRMATIVE = {"yes", "yeah", "yep", "haan", "ha", "हाँ", "हां", "होय", "ஆம்",
                "ಹೌದು", "sure"}

_CONDITION_KEYWORDS = {
    "diabetes", "sugar", "diabetic", "bp", "blood pressure", "hypertension",
    "heart", "cardiac", "asthma", "thyroid", "cancer", "kidney", "cholesterol",
    "मधुमेह", "रक्तचाप", "रक्तदाब", "हृदय", "நீரிழிவு", "இரத்த அழுத்தம்",
    "ಮಧುಮೇಹ", "ರಕ್ತದೊತ್ತಡ",
}

_ALONE = {"alone", "myself", "just me", "only me", "single", "me only",
          "akela", "ekta", "fakt mi"}

_NAME_FILLERS = [
    "my name is", "my name's", "i am", "i'm", "this is", "myself",
    "mera naam", "mera nam", "maza nav", "majha nav", "naam", "name is",
    "en peyar", "nanna hesaru", "naan", "என் பெயர்", "ನನ್ನ ಹೆಸರು",
    "मेरा नाम", "माझे नाव", "है", "आहे",
]


def extract_first_number(text: str):
    """Return the first integer found in `text` (digits of any script, or a word)."""
    if not text:
        return None
    nums = []
    cur = ""
    for ch in text:
        if ch.isdigit():
            try:
                cur += str(unicodedata.digit(ch))
            except (TypeError, ValueError):
                cur += ch
        else:
            if cur:
                nums.append(int(cur))
                cur = ""
    if cur:
        nums.append(int(cur))
    if nums:
        return nums[0]
    low = text.lower()
    for word, val in _NUM_WORDS.items():
        if re.search(r"\b" + re.escape(word) + r"\b", low):
            return val
    return None


def parse_age(text: str):
    n = extract_first_number(text)
    if n is not None and 1 <= n <= 120:
        return n
    return None


def parse_family_size(text: str):
    low = text.lower()
    if any(a in low for a in _ALONE):
        return 1
    if any(neg in low for neg in {"no one", "nobody"}):
        return 1
    n = extract_first_number(text)
    if n is not None and 1 <= n <= 20:
        return n
    return None


def parse_conditions(text: str):
    """Return a list of detected conditions; empty list means 'none stated'."""
    low = text.lower()
    found = [k for k in _CONDITION_KEYWORDS if k in low]
    if found:
        return found
    # explicit negation -> none
    if any(neg in low for neg in _NEGATIVE):
        return []
    # generic 'yes' without specifics -> mark a pre-existing condition
    if any(aff in low.split() for aff in _AFFIRMATIVE) or any(
        aff in low for aff in {"हाँ", "होय", "ஆம்", "ಹೌದು"}
    ):
        return ["pre-existing condition"]
    return []


def parse_budget(text: str):
    """Return 'high' or 'low' (or None if truly empty)."""
    if not text or not text.strip():
        return None
    low = text.lower()
    if any(w in low for w in {"high", "best", "maximum", "comprehensive", "premium",
                              "zyada", "jasta", "more"}):
        return "high"
    if any(w in low for w in {"low", "cheap", "minimum", "basic", "kam", "less",
                              "budget"}):
        return "low"
    n = extract_first_number(text)
    if n is not None:
        return "high" if n >= HIGH_BUDGET_THRESHOLD else "low"
    return "low"


def parse_name(text: str) -> str:
    """Best-effort name extraction; returns a cleaned name or 'Caller'."""
    if not text or not text.strip():
        return "Caller"
    cleaned = text.strip()
    low = cleaned.lower()
    for filler in _NAME_FILLERS:
        idx = low.find(filler)
        if idx != -1:
            cleaned = cleaned[idx + len(filler):].strip(" .,-")
            low = cleaned.lower()
    cleaned = cleaned.strip(" .,-")
    if not cleaned:
        return text.strip()
    # keep it short: first 3 tokens
    tokens = cleaned.split()
    name = " ".join(tokens[:3])
    # title-case only if it looks Latin
    if all("a" <= c.lower() <= "z" or c == " " for c in name):
        name = name.title()
    return name or "Caller"
