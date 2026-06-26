"""Twilio <Gather>/<Say> webhook — the lightweight, dependency-free telephony path.

This is the most reliable way to take a real phone call: it needs only fastapi +
twilio (no Whisper/CUDA/ffmpeg). It reuses the exact same rule-based brain as the
simulator and the Pipecat pipeline, and does automatic language detection +
switching from each transcript (Twilio recognizes speech; we detect the language
from the returned text and switch every subsequent <Say>/<Gather>).

Run:  uvicorn app.fallback:app --host 0.0.0.0 --port 8080
Point your Twilio number's Voice webhook at  POST https://<ngrok>/voice
"""

from fastapi import FastAPI, Request, Response
from twilio.twiml.voice_response import VoiceResponse, Gather

from .config import DEFAULT_LANGUAGE, TWILIO_LANG, SESSIONS_DIR
from .core import dialog, language, i18n
from .core import session as session_mod
from .core.session import Session

app = FastAPI(title="SecureHealth Voice Bot (Twilio Gather/Say)")

# In-memory session store keyed by Twilio CallSid.
SESSIONS: dict[str, Session] = {}


def _voice(lang: str):
    info = TWILIO_LANG.get(lang, TWILIO_LANG["en"])
    return info["voice"], info["code"]


def _xml(resp: VoiceResponse) -> Response:
    return Response(content=str(resp), media_type="application/xml")


def _gather_with(resp: VoiceResponse, text: str, lang: str):
    """Speak `text` in `lang` and then listen for the caller's reply."""
    voice, code = _voice(lang)
    gather = Gather(
        input="speech",
        action="/handle",
        method="POST",
        language=code,
        speech_timeout="auto",
        action_on_empty_result=True,
    )
    gather.say(text, voice=voice, language=code)
    resp.append(gather)


@app.post("/voice")
async def voice(request: Request):
    """Inbound call entry point: greet + first question, then listen."""
    form = await request.form()
    call_sid = form.get("CallSid", "web-test")

    sess = Session(session_id=call_sid, current_lang=DEFAULT_LANGUAGE)
    session_mod.note_language(sess, DEFAULT_LANGUAGE)
    greeting = dialog.begin(sess)
    SESSIONS[call_sid] = sess

    resp = VoiceResponse()
    _gather_with(resp, greeting, sess.current_lang)
    return _xml(resp)


@app.post("/handle")
async def handle(request: Request):
    """Process one caller utterance and respond in the detected language."""
    form = await request.form()
    call_sid = form.get("CallSid", "web-test")
    speech = (form.get("SpeechResult") or "").strip()

    sess = SESSIONS.get(call_sid)
    if sess is None:
        # Lost session (e.g. server restarted) — restart politely.
        sess = Session(session_id=call_sid, current_lang=DEFAULT_LANGUAGE)
        dialog.begin(sess)
        SESSIONS[call_sid] = sess

    resp = VoiceResponse()

    # No speech captured: re-prompt in the current language without advancing.
    if not speech:
        reprompt = i18n.t(sess.current_lang, "reprompt")
        _gather_with(resp, reprompt, sess.current_lang)
        return _xml(resp)

    detected = language.detect(speech, fallback=sess.current_lang)
    reply, done = dialog.respond(sess, speech, detected)

    if done:
        voice, code = _voice(sess.current_lang)
        resp.say(reply, voice=voice, language=code)
        resp.hangup()
        session_mod.finalize(sess, out_dir=SESSIONS_DIR)
        SESSIONS.pop(call_sid, None)
    else:
        _gather_with(resp, reply, sess.current_lang)
    return _xml(resp)


@app.get("/health")
async def health():
    return {"status": "ok", "active_calls": len(SESSIONS)}
