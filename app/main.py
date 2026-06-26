"""FastAPI entry point for Twilio Voice and Media Streams."""

import json

from fastapi import FastAPI, Request, Response, WebSocket
from twilio.twiml.voice_response import Connect, VoiceResponse

from . import config
from .core.session import Session

app = FastAPI(title="SecureHealth Voice Bot (Pipecat + Twilio Media Streams)")


def _ws_url(request: Request) -> str:
    if config.PUBLIC_BASE_URL:
        host = config.PUBLIC_BASE_URL.replace("https://", "").replace("http://", "").rstrip("/")
    else:
        host = request.headers.get("host", f"localhost:{config.PORT}")
    return f"wss://{host}/ws"


@app.api_route("/voice", methods=["GET", "POST"])
async def voice(request: Request):
    resp = VoiceResponse()
    connect = Connect()
    connect.stream(url=_ws_url(request))
    resp.append(connect)
    return Response(content=str(resp), media_type="application/xml")


@app.websocket("/ws")
async def media_stream(websocket: WebSocket):
    await websocket.accept()

    messages = websocket.iter_text()
    await messages.__anext__()
    start = json.loads(await messages.__anext__())
    stream_sid = start["start"]["streamSid"]
    call_sid = start["start"].get("callSid", stream_sid)

    session = Session(session_id=call_sid, current_lang=config.DEFAULT_LANGUAGE)

    from pipecat.pipeline.runner import PipelineRunner
    from .voice.pipeline import build_task

    task = build_task(websocket, stream_sid, session)
    runner = PipelineRunner(handle_sigint=False)
    await runner.run(task)


@app.get("/health")
async def health():
    return {"status": "ok", "brain": config.BRAIN, "model": config.WHISPER_MODEL}
