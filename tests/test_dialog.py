from app.core import dialog
from app.core.session import Session


def run(answers, start_lang="en"):
    sess = Session(session_id="test", current_lang=start_lang)
    dialog.begin(sess)
    done = False
    for text, lang in answers:
        reply, done = dialog.respond(sess, text, lang)
    return sess, done


def test_full_english_flow_reaches_recommendation():
    sess, done = run([
        ("My name is Ravi", "en"),
        ("35", "en"),
        ("4", "en"),
        ("no", "en"),
        ("1500", "en"),
    ])
    assert done is True
    assert sess.state == "DONE"
    assert sess.recommendation["plan_key"] == "family_floater"
    assert sess.details["name"] == "Ravi"


def test_language_switch_mid_call():
    sess, _ = run([
        ("My name is Anita", "en"),
        ("ஐம்பத்தைந்து", "ta"),     # switches to Tamil
    ])
    # Bot's last turn should now be in Tamil
    assert sess.current_lang == "ta"
    assert sess.transcript[-1]["lang"] == "ta"


def test_senior_path():
    sess, done = run([
        ("Sunita", "en"),
        ("68", "en"),
        ("1", "en"),
        ("no", "en"),
        ("500", "en"),
    ])
    assert sess.recommendation["plan_key"] == "senior"
    assert done
