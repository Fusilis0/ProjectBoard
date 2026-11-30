"""The transcript pane: a read-only, scrollable view of one session's messages.

The pane shows text and never interprets it, so the agent's words appear as typed. It follows the
newest line while the human is at the bottom, and it leaves the view alone once they have scrolled
up, so a poll never moves a message they are reading.
"""

from __future__ import annotations

from collections.abc import Sequence

from PySide6.QtWidgets import QPlainTextEdit, QWidget

from projectboard.transcript import TranscriptItem, render_text

MIN_HEIGHT = 140
FOLLOW_SLACK = 4


class TranscriptPane(QPlainTextEdit):
    """Plain, read-only, word-wrapped transcript text with follow-the-newest scrolling."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("transcript")
        self.setReadOnly(True)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.setMinimumHeight(MIN_HEIGHT)
        self.setPlaceholderText("No messages yet.")
        self._shown = ""

    def show_items(self, items: Sequence[TranscriptItem]) -> None:
        self._show(render_text(items))

    def show_note(self, text: str) -> None:
        self._show(text)

    def clear_session(self) -> None:
        self._show("")

    def _show(self, text: str) -> None:
        if text == self._shown:
            return
        bar = self.verticalScrollBar()
        follow = not self._shown or bar.value() >= bar.maximum() - FOLLOW_SLACK
        position = bar.value()
        self.setPlainText(text)
        self._shown = text
        bar.setValue(bar.maximum() if follow else position)
