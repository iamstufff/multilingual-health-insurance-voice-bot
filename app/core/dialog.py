"""Transport-independent conversation engine."""

import logging
from typing import Protocol, Tuple

from . import i18n, parsing, recommend
from . import session as session_mod
from .session import Session

logger = logging.getLogger(__name__)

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
        if lang:
            session.current_lang = lang
            session_mod.note_language(session, lang)
        L = session.current_lang
        session_mod.add_turn(session, "user", user_text, L)

        reply, done = self._advance(session, user_text, L)
        session_mod.add_turn(session, "bot", reply, L)
        return reply, done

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

        return i18n.t(L, "closing"), True


def get_brain() -> Brain:
    from .. import config
    if config.GEMINI_API_KEY and config.BRAIN.lower() != "rule":
        try:
            from .gemini_brain import GeminiBrain
            return GeminiBrain()
        except Exception as e:
            logger.warning("Gemini brain unavailable; using rule brain: %s", e)
    return RuleBrain()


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
