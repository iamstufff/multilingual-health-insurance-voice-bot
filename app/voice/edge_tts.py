"""edge-tts text-to-speech as a Pipecat service (free, no API key).

Picks the neural voice for the session's current language, synthesizes the reply,
decodes the MP3 to 8 kHz mono PCM (Twilio's format), and streams it back as small
audio frames. Requires ffmpeg on the host (used by pydub for MP3 decoding).

Targets pipecat-ai==0.0.53.
"""

import io

import edge_tts
from pydub import AudioSegment

from pipecat.frames.frames import TTSAudioRawFrame, TTSStartedFrame, TTSStoppedFrame
from pipecat.services.ai_services import TTSService

from .. import config

_TWILIO_SR = 8000  # Twilio Media Streams use 8 kHz


class EdgeTTS(TTSService):
    def __init__(self, session_getter, **kwargs):
        super().__init__(sample_rate=_TWILIO_SR, **kwargs)
        # session_getter() -> Session, so we can read the live current language.
        self._session_getter = session_getter

    def _voice(self) -> str:
        sess = self._session_getter()
        lang = getattr(sess, "current_lang", "en") if sess else "en"
        return config.EDGE_TTS_VOICE.get(lang, config.EDGE_TTS_VOICE["en"])

    async def run_tts(self, text: str):
        if not text or not text.strip():
            return
        yield TTSStartedFrame()

        # edge-tts streams MP3 chunks; collect then decode to PCM.
        mp3 = b""
        communicate = edge_tts.Communicate(text, self._voice())
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                mp3 += chunk["data"]

        seg = (
            AudioSegment.from_file(io.BytesIO(mp3), format="mp3")
            .set_channels(1)
            .set_frame_rate(_TWILIO_SR)
            .set_sample_width(2)
        )
        pcm = seg.raw_data

        # Emit ~20 ms frames.
        frame_bytes = int(_TWILIO_SR * 0.02) * 2
        for i in range(0, len(pcm), frame_bytes):
            yield TTSAudioRawFrame(pcm[i:i + frame_bytes], _TWILIO_SR, 1)

        yield TTSStoppedFrame()
