"""Pipecat processor that bridges STT frames to the dialog engine."""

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
        self._lang_getter = lang_getter

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)

        if isinstance(frame, StartFrame):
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

        await self.push_frame(frame, direction)
