from app.core import language


def test_native_scripts():
    assert language.detect("Hello, I want health insurance") == "en"
    assert language.detect("मुझे स्वास्थ्य बीमा चाहिए") == "hi"
    assert language.detect("मला आरोग्य विमा हवा आहे") == "mr"   # Marathi markers (मला, आहे)
    assert language.detect("எனக்கு சுகாதார காப்பீடு வேண்டும்") == "ta"
    assert language.detect("ನನಗೆ ಆರೋಗ್ಯ ವಿಮೆ ಬೇಕು") == "kn"


def test_romanized_fallback():
    assert language.detect("mujhe bima chahiye") == "hi"
    assert language.detect("mala vima pahije ahe") == "mr"
    assert language.detect("enakku kappidu venum") == "ta"
    assert language.detect("nanage vime beku") == "kn"


def test_empty_returns_fallback():
    assert language.detect("", fallback="kn") == "kn"
