"""Optional Twilio Gather/Say fallback server."""

from fastapi import FastAPI, Request, Response
from twilio.twiml.voice_response import VoiceResponse, Gather

from .config import DEFAULT_LANGUAGE, TWILIO_LANG, SESSIONS_DIR
from .core import dialog, language, i18n
from .core import session as session_mod
from .core.session import Session

app = FastAPI(title="SecureHealth Voice Bot (Twilio Gather/Say)")

SESSIONS: dict[str, Session] = {}


def _voice(lang: str):
    info = TWILIO_LANG.get(lang, TWILIO_LANG["en"])
    return info["voice"], info["code"]


def _xml(resp: VoiceResponse) -> Response:
    return Response(content=str(resp), media_type="application/xml")


def _gather_with(resp: VoiceResponse, text: str, lang: str):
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
    form = await request.form()
    call_sid = form.get("CallSid", "web-test")
    speech = (form.get("SpeechResult") or "").strip()

    sess = SESSIONS.get(call_sid)
    if sess is None:
        sess = Session(session_id=call_sid, current_lang=DEFAULT_LANGUAGE)
        dialog.begin(sess)
        SESSIONS[call_sid] = sess

    resp = VoiceResponse()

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
