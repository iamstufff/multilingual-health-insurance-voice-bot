"""Pipecat FrameProcessor that runs our brain (Gemini, or rule-based fallback).

It sits between the STT and TTS services:
  - On StartFrame it greets the caller.
  - On each TranscriptionFrame it runs dialog.respond() with the language detected by
    Whisper, then pushes the bot's reply downstream as a TextFrame for the TTS to speak.
  - When the conversation is complete it finalizes the session (transcript +
    recommendation) and ends the pipeline.
"""

from pipecat.frames.frames import (
    EndFrame,
    Frame,
    StartFrame,
    TextFrame,
    TranscriptionFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from ..core import dialog
from ..core import session as session_mod
from ..core.session import Session


class DialogProcessor(FrameProcessor):
    def __init__(self, session: Session, lang_getter):
        super().__init__()
        self._session = session
        self._lang_getter = lang_getter  # () -> last language detected by the STT

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)

        if isinstance(frame, StartFrame):
            # Let the pipeline start, then greet.
            await self.push_frame(frame, direction)
            greeting = dialog.begin(self._session)
            await self.push_frame(TextFrame(greeting))
            return

        if isinstance(frame, TranscriptionFrame) and frame.text.strip():
            lang = self._lang_getter() or self._session.current_lang
            reply, done = dialog.respond(self._session, frame.text.strip(), lang)
            await self.push_frame(TextFrame(reply))
            if done:
                session_mod.finalize(self._session)
                await self.push_frame(EndFrame())
            return

        # Pass everything else through.
        await self.push_frame(frame, direction)
