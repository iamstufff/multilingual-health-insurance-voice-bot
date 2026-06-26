"""Whisper STT service with language auto-detection."""

import audioop

import numpy as np
from faster_whisper import WhisperModel

from pipecat.frames.frames import TranscriptionFrame
from pipecat.services.ai_services import SegmentedSTTService
from pipecat.utils.time import time_now_iso8601

from .. import config
from ..core import language as lang_detect

_WHISPER_SR = 16000  # faster-whisper expects 16 kHz mono float32
_SUPPORTED = {"en", "hi", "mr", "ta", "kn"}


class WhisperSTT(SegmentedSTTService):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._model = WhisperModel(
            config.WHISPER_MODEL,
            device=config.WHISPER_DEVICE,
            compute_type=config.WHISPER_COMPUTE,
        )
        self.detected_language = config.DEFAULT_LANGUAGE

    async def run_stt(self, audio: bytes):
        in_rate = getattr(self, "sample_rate", None) or getattr(self, "_sample_rate", None) or 16000
        if in_rate != _WHISPER_SR:
            audio, _ = audioop.ratecv(audio, 2, 1, in_rate, _WHISPER_SR, None)
        samples = np.frombuffer(audio, dtype=np.int16).astype(np.float32) / 32768.0

        segments, info = self._model.transcribe(samples, language=None, beam_size=1)
        text = " ".join(s.text for s in segments).strip()

        lang = info.language if info.language in _SUPPORTED else lang_detect.detect(text, self.detected_language)
        if lang in _SUPPORTED:
            self.detected_language = lang

        if text:
            yield TranscriptionFrame(text, "", time_now_iso8601())
