"""Session state + transcript persistence.

A Session holds everything about one call: collected details, the turn-by-turn
transcript (with per-turn language), the language-switch history, and the final
recommendation. On completion it is written to sessions/ as both JSON (machine
readable) and TXT (human readable) — satisfying requirement #4.
"""

import json
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone

from . import i18n


@dataclass
class Session:
    session_id: str
    current_lang: str = "en"
    state: str = "START"
    attempts: int = 0
    details: dict = field(default_factory=dict)
    transcript: list = field(default_factory=list)
    lang_history: list = field(default_factory=list)
    llm_history: list = field(default_factory=list)   # used by the Gemini brain
    recommendation: dict | None = None
    started_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def add_turn(session: Session, speaker: str, text: str, lang: str) -> None:
    session.transcript.append({
        "speaker": speaker,          # 'bot' or 'user'
        "lang": lang,
        "text": text,
        "ts": datetime.now(timezone.utc).isoformat(),
    })


def note_language(session: Session, lang: str) -> None:
    if lang and (not session.lang_history or session.lang_history[-1] != lang):
        session.lang_history.append(lang)


def finalize(session: Session, out_dir: str = "sessions") -> dict:
    """Write JSON + TXT transcript files. Returns the file paths."""
    os.makedirs(out_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    base = os.path.join(out_dir, f"{session.session_id}_{ts}")

    data = asdict(session)
    data["ended_at"] = datetime.now(timezone.utc).isoformat()
    if session.recommendation:
        data["recommendation_text"] = i18n.render_recommendation(
            session.current_lang, session.recommendation
        )

    json_path = base + ".json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    txt_path = base + ".txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("SecureHealth Insurance — Call Transcript\n")
        f.write("=" * 48 + "\n")
        f.write(f"Session   : {session.session_id}\n")
        f.write(f"Started   : {session.started_at}\n")
        f.write(f"Languages : {', '.join(i18n.LANGUAGE_NAMES.get(l, l) for l in session.lang_history) or 'n/a'}\n")
        f.write("\nCaller details:\n")
        for k, v in session.details.items():
            f.write(f"  - {k}: {v}\n")
        f.write("\nConversation:\n")
        for turn in session.transcript:
            who = "BOT " if turn["speaker"] == "bot" else "USER"
            f.write(f"  [{turn['lang']}] {who}: {turn['text']}\n")
        if session.recommendation:
            f.write("\nFinal recommendation:\n")
            f.write(f"  Plan : {session.recommendation['plan_key']}\n")
            f.write(f"  Cover: {session.recommendation['cover']}\n")
            f.write(f"  Premium: {session.recommendation['premium']}\n")
            f.write("\n  " + i18n.render_recommendation(session.current_lang, session.recommendation) + "\n")

    return {"json": json_path, "txt": txt_path}
