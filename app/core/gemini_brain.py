"""Gemini-powered conversational brain (the AI 'inference' layer).

Implements the same Brain interface as RuleBrain (begin/respond), so it drops
straight into the existing dialog/voice/simulator stack. Gemini handles natural-
language understanding and replies in the caller's own language (auto-detecting and
switching), while the policy figures stay fixed and deterministic: we only let the
model choose a plan_key, then look up the real cover/premium from core.policies.
"""

import json

from . import i18n, policies
from . import session as session_mod
from .session import Session
from .. import config

SYSTEM_PROMPT = """You are 'Asha', a warm, concise voice assistant for SecureHealth, an Indian health-insurance company. You are on a phone call, so keep every reply to 1-2 short, natural sentences.

GOAL: run a short health-insurance intake, then recommend exactly ONE policy and explain why in one line.

Collect, roughly in this order but adapt to what the caller already said:
name, age, number of family members to cover (including themselves), any pre-existing medical conditions, and approximate monthly premium budget in rupees. Ask ONE thing at a time.

LANGUAGE: Detect the caller's language from their latest message and ALWAYS reply in that SAME language, in native script. Supported: English (en), Hindi (hi), Marathi (mr), Tamil (ta), Kannada (kn). If the caller switches language, switch with them immediately.

POLICIES — recommend exactly one and use these EXACT figures (never invent others):
- essential: Essential Individual Plan, 5 Lakh cover, 450/month. For a single young person, no conditions, low budget.
- family_floater: Family Floater Plan, 10 Lakh shared cover, 1200/month. When covering more than one family member.
- comprehensive: Comprehensive Health Plan, 25 Lakh cover, 2500/month. When there is a pre-existing condition, or the caller wants extensive cover / has a higher budget.
- senior: Senior Citizen Health Plan, 10 Lakh cover, 3000/month. When the primary person is aged 60 or above.

DECISION PRIORITY (first match wins): age>=60 -> senior; else any pre-existing condition -> comprehensive; else more than one member -> family_floater; else budget>=2000/month -> comprehensive; else essential.

When you have enough information, give the recommendation with a one-line reason and a brief thank-you, and set done=true.

OUTPUT: respond with ONLY a single JSON object (no markdown fences), with keys:
{
  "reply": "<exactly what you say to the caller, in their language>",
  "language": "<en|hi|mr|ta|kn>",
  "details": {"name": "...", "age": 0, "family_size": 0, "conditions": ["..."], "budget": "low|high"},
  "plan_key": "<essential|family_floater|comprehensive|senior or null until you recommend>",
  "done": false
}
Include in "details" only the fields you actually know so far."""

_REASON_FOR_PLAN = {
    "senior": ["senior"],
    "comprehensive": ["conditions"],
    "family_floater": ["family"],
    "essential": ["basic"],
}


class GeminiBrain:
    def __init__(self):
        import google.generativeai as genai  # imported lazily

        genai.configure(api_key=config.GEMINI_API_KEY)
        self._model = genai.GenerativeModel(
            config.GEMINI_MODEL,
            system_instruction=SYSTEM_PROMPT,
            generation_config={"response_mime_type": "application/json"},
        )

    def begin(self, session: Session) -> str:
        # Fixed greeting (saves an API round-trip); Gemini takes over from here.
        text = i18n.t(session.current_lang, "greeting") + " " + i18n.t(session.current_lang, "ask_name")
        session.state = "IN_PROGRESS"
        session.llm_history.append({"role": "model", "parts": [text]})
        session_mod.add_turn(session, "bot", text, session.current_lang)
        return text

    def respond(self, session: Session, user_text: str, lang: str):
        session.llm_history.append({"role": "user", "parts": [user_text]})
        session_mod.add_turn(session, "user", user_text, lang or session.current_lang)

        try:
            resp = self._model.generate_content(session.llm_history)
            data = json.loads(resp.text)
        except Exception as e:
            # Hard failure (network/quota/parse) — degrade gracefully.
            reply = i18n.t(session.current_lang, "reprompt")
            session_mod.add_turn(session, "bot", reply, session.current_lang)
            session.llm_history.append({"role": "model", "parts": [reply]})
            print(f"[gemini_brain] error: {e}")
            return reply, False

        reply = data.get("reply", "").strip() or i18n.t(session.current_lang, "reprompt")
        detected = data.get("language") or lang or session.current_lang
        if detected in i18n.SUPPORTED:
            session.current_lang = detected
            session_mod.note_language(session, detected)

        details = data.get("details") or {}
        for k in ("name", "age", "family_size", "conditions", "budget"):
            if k in details and details[k] not in (None, "", []):
                session.details[k] = details[k]

        plan_key = data.get("plan_key")
        if plan_key in policies.POLICIES:
            pol = policies.POLICIES[plan_key]
            session.recommendation = {
                "plan_key": plan_key,
                "cover": pol["cover"],
                "premium": pol["premium"],
                "reason_keys": _REASON_FOR_PLAN.get(plan_key, ["basic"]),
            }

        done = bool(data.get("done"))
        if done:
            session.state = "DONE"

        session.llm_history.append({"role": "model", "parts": [reply]})
        session_mod.add_turn(session, "bot", reply, session.current_lang)
        return reply, done
