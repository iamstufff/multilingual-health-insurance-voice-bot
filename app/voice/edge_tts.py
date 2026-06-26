"""edge-tts service for Twilio Media Streams audio."""

import io

import av
import edge_tts

from pipecat.frames.frames import TTSAudioRawFrame, TTSStartedFrame, TTSStoppedFrame
from pipecat.services.ai_services import TTSService

from .. import config

_TWILIO_SR = 8000


def _mp3_to_pcm(mp3_bytes: bytes, target_sr: int) -> bytes:
    container = av.open(io.BytesIO(mp3_bytes))
    resampler = av.AudioResampler(format="s16", layout="mono", rate=target_sr)
    out = bytearray()
    for frame in container.decode(audio=0):
        for rframe in resampler.resample(frame):
            out += rframe.to_ndarray().tobytes()
    for rframe in resampler.resample(None):
        out += rframe.to_ndarray().tobytes()
    container.close()
    return bytes(out)


class EdgeTTS(TTSService):
    def __init__(self, session_getter, **kwargs):
        super().__init__(sample_rate=_TWILIO_SR, **kwargs)
        self._session_getter = session_getter

    def _voice(self) -> str:
        sess = self._session_getter()
        lang = getattr(sess, "current_lang", "en") if sess else "en"
        return config.EDGE_TTS_VOICE.get(lang, config.EDGE_TTS_VOICE["en"])

    async def run_tts(self, text: str):
        if not text or not text.strip():
            return
        yield TTSStartedFrame()

        mp3 = b""
        communicate = edge_tts.Communicate(text, self._voice())
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                mp3 += chunk["data"]

        pcm = _mp3_to_pcm(mp3, _TWILIO_SR)

        frame_bytes = int(_TWILIO_SR * 0.02) * 2
        for i in range(0, len(pcm), frame_bytes):
            yield TTSAudioRawFrame(pcm[i:i + frame_bytes], _TWILIO_SR, 1)

        yield TTSStoppedFrame()
