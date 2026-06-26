from app.core.gemini_brain import GeminiBrain
from app.core.session import Session


class FailingModel:
    def generate_content(self, _history):
        raise RuntimeError("quota exceeded")


def test_gemini_error_falls_back_to_rule_flow():
    brain = GeminiBrain.__new__(GeminiBrain)
    brain._model = FailingModel()
    sess = Session(session_id="test", current_lang="en")

    brain.begin(sess)
    reply, done = brain.respond(sess, "My name is Ravi", "en")

    assert done is False
    assert sess.state == "ASK_AGE"
    assert sess.details["name"] == "Ravi"
    assert "age" in reply.lower()
