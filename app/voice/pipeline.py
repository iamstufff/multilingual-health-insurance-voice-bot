"""Assemble the Pipecat pipeline for one Twilio Media Streams call.

    Twilio  <->  transport.input()
                     -> WhisperSTT (faster-whisper, auto language detect)
                     -> DialogProcessor (Gemini brain / rule fallback)
                     -> EdgeTTS (edge-tts neural voice per language)
                 transport.output()  <->  Twilio

Targets pipecat-ai==0.0.53.
"""

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.serializers.twilio import TwilioFrameSerializer
from pipecat.transports.network.fastapi_websocket import (
    FastAPIWebsocketParams,
    FastAPIWebsocketTransport,
)

from ..core.session import Session
from .dialog_processor import DialogProcessor
from .edge_tts import EdgeTTS
from .whisper_stt import WhisperSTT


def build_task(websocket, stream_sid: str, session: Session) -> PipelineTask:
    serializer = TwilioFrameSerializer(stream_sid)

    transport = FastAPIWebsocketTransport(
        websocket=websocket,
        params=FastAPIWebsocketParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            add_wav_header=False,
            vad_enabled=True,
            vad_analyzer=SileroVADAnalyzer(),
            serializer=serializer,
        ),
    )

    stt = WhisperSTT()
    brain = DialogProcessor(session, lang_getter=lambda: stt.detected_language)
    tts = EdgeTTS(session_getter=lambda: session)

    pipeline = Pipeline([
        transport.input(),
        stt,
        brain,
        tts,
        transport.output(),
    ])

    return PipelineTask(pipeline, PipelineParams(allow_interruptions=True))
