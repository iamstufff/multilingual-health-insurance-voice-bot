"""FastAPI server: Twilio voice webhook + Media Streams WebSocket (Pipecat).

Flow:
  1. Twilio calls POST /voice on an inbound call. We return TwiML that opens a
     bidirectional Media Stream to wss://<host>/ws via <Connect><Stream>.
  2. Twilio connects the WebSocket; we read the stream SID from its first messages,
     build the Pipecat pipeline for that call, and run it until the conversation ends.

Run:  uvicorn app.main:app --host 0.0.0.0 --port 8080
Point your Twilio number's Voice webhook at  POST https://<ngrok>/voice
"""

import json

from fastapi import FastAPI, Request, Response, WebSocket
from twilio.twiml.voice_response import Connect, VoiceResponse

from . import config
from .core.session import Session

app = FastAPI(title="SecureHealth Voice Bot (Pipecat + Twilio Media Streams)")


def _ws_url(request: Request) -> str:
    """Build the wss:// URL for the Media Stream from PUBLIC_BASE_URL or the request host."""
    if config.PUBLIC_BASE_URL:
        host = config.PUBLIC_BASE_URL.replace("https://", "").replace("http://", "").rstrip("/")
    else:
        host = request.headers.get("host", f"localhost:{config.PORT}")
    return f"wss://{host}/ws"


@app.post("/voice")
async def voice(request: Request):
    """Return TwiML that connects the call to our Media Streams WebSocket."""
    resp = VoiceResponse()
    connect = Connect()
    connect.stream(url=_ws_url(request))
    resp.append(connect)
    # <Connect> holds the call open for the duration of the stream.
    return Response(content=str(resp), media_type="application/xml")


@app.websocket("/ws")
async def media_stream(websocket: WebSocket):
    """Run the Pipecat pipeline for one Twilio Media Streams connection."""
    await websocket.accept()

    # Twilio sends a 'connected' then a 'start' message; the latter has the stream SID.
    messages = websocket.iter_text()
    await messages.__anext__()                         # 'connected'
    start = json.loads(await messages.__anext__())     # 'start'
    stream_sid = start["start"]["streamSid"]
    call_sid = start["start"].get("callSid", stream_sid)

    session = Session(session_id=call_sid, current_lang=config.DEFAULT_LANGUAGE)

    # Imported here so the lightweight endpoints work even if heavy deps are absent.
    from pipecat.pipeline.runner import PipelineRunner
    from .voice.pipeline import build_task

    task = build_task(websocket, stream_sid, session)
    runner = PipelineRunner(handle_sigint=False)
    await runner.run(task)


@app.get("/health")
async def health():
    return {"status": "ok", "brain": config.BRAIN, "model": config.WHISPER_MODEL}
