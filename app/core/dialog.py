"""Conversation engine (the rule-based 'brain').

Pure and transport-agnostic: it operates only on a Session plus the user's text and
detected language, returning the bot's reply. The same engine therefore powers the
CLI simulator, the Pipecat voice pipeline, and the Twilio <Gather>/<Say> fallback.

LLM-ready by design: both entry points are exposed through the `Brain` protocol
below. To add the optional Gemini layer later, implement a `GeminiBrain` with the
same two methods (begin/respond) that uses the LLM for NLU + off-script questions
and still calls core.recommend.recommend() for the final, deterministic decision.
"""

from typing import Protocol, Tuple

from . import i18n, parsing, recommend
from . import session as session_mod
from .session import Session

# Conversation states, in order.
STATES = ["START", "ASK_NAME", "ASK_AGE", "ASK_FAMILY", "ASK_CONDITIONS", "ASK_BUDGET", "DONE"]


class Brain(Protocol):
    def begin(self, session: Session) -> str: ...
    def respond(self, session: Session, user_text: str, lang: str) -> Tuple[str, bool]: ...


class RuleBrain:
    """Deterministic state-machine implementation of Brain."""

    def begin(self, session: Session) -> str:
        session.state = "ASK_NAME"
        text = i18n.t(session.current_lang, "greeting") + " " + i18n.t(session.current_lang, "ask_name")
        session_mod.add_turn(session, "bot", text, session.current_lang)
        return text

    def respond(self, session: Session, user_text: str, lang: str) -> Tuple[str, bool]:
        # Switch language automatically based on what the caller just said.
        if lang:
            session.current_lang = lang
            session_mod.note_language(session, lang)
        L = session.current_lang
        session_mod.add_turn(session, "user", user_text, L)

        reply, done = self._advance(session, user_text, L)
        session_mod.add_turn(session, "bot", reply, L)
        return reply, done

    # --- internal state transitions ---------------------------------------
    def _advance(self, session: Session, text: str, L: str) -> Tuple[str, bool]:
        state = session.state

        if state == "ASK_NAME":
            session.details["name"] = parsing.parse_name(text)
            session.state = "ASK_AGE"
            return i18n.t(L, "ask_age"), False

        if state == "ASK_AGE":
            age = parsing.parse_age(text)
            if age is None and session.attempts < 1:
                session.attempts += 1
                return i18n.t(L, "reprompt") + " " + i18n.t(L, "ask_age"), False
            session.attempts = 0
            session.details["age"] = age
            session.state = "ASK_FAMILY"
            return i18n.t(L, "ask_family"), False

        if state == "ASK_FAMILY":
            fam = parsing.parse_family_size(text)
            if fam is None and session.attempts < 1:
                session.attempts += 1
                return i18n.t(L, "reprompt") + " " + i18n.t(L, "ask_family"), False
            session.attempts = 0
            session.details["family_size"] = fam or 1
            session.state = "ASK_CONDITIONS"
            return i18n.t(L, "ask_conditions"), False

        if state == "ASK_CONDITIONS":
            session.details["conditions"] = parsing.parse_conditions(text)
            session.state = "ASK_BUDGET"
            return i18n.t(L, "ask_budget"), False

        if state == "ASK_BUDGET":
            session.details["budget"] = parsing.parse_budget(text)
            rec = recommend.recommend(session.details)
            session.recommendation = rec
            session.state = "DONE"
            reply = i18n.render_recommendation(L, rec) + " " + i18n.t(L, "closing")
            return reply, True

        # DONE or unknown — close gracefully.
        return i18n.t(L, "closing"), True


def get_brain() -> Brain:
    """Select the brain: Gemini when a key is configured (and not disabled),
    otherwise the deterministic rule engine. Falls back to RuleBrain if the
    Gemini SDK/key is unavailable, so the bot always works."""
    from .. import config
    if config.GEMINI_API_KEY and config.BRAIN.lower() != "rule":
        try:
            from .gemini_brain import GeminiBrain
            return GeminiBrain()
        except Exception as e:  # missing package, bad key, etc.
            print(f"[dialog] Gemini brain unavailable ({e}); using rule-based brain.")
    return RuleBrain()


# Lazily-instantiated shared brain.
_brain: Brain | None = None


def _active() -> Brain:
    global _brain
    if _brain is None:
        _brain = get_brain()
    return _brain


def set_brain(brain: Brain) -> None:
    global _brain
    _brain = brain


def begin(session: Session) -> str:
    return _active().begin(session)


def respond(session: Session, user_text: str, lang: str) -> Tuple[str, bool]:
    return _active().respond(session, user_text, lang)
