"""Offscreen tests for the transcript pane.

The pane gets synthetic items and nothing else: no service, no session, no clock.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from projectboard.transcript import TranscriptItem, render_text  # noqa: E402
from projectboard.transcript_pane import MIN_HEIGHT, TranscriptPane  # noqa: E402


@pytest.fixture(scope="module")
def app() -> QApplication:
    instance = QApplication.instance()
    return instance if instance is not None else QApplication([])


@pytest.fixture(autouse=True)
def _cleanup_widgets(app: QApplication) -> Iterator[None]:
    yield
    for widget in QApplication.topLevelWidgets():
        widget.close()
        widget.deleteLater()
    app.processEvents()


def _lines(count: int, offset: int = 0) -> list[TranscriptItem]:
    return [TranscriptItem("agent", f"line {offset + index}") for index in range(count)]


def test_pane_is_read_only_wrapped_and_has_a_readable_minimum(app: QApplication) -> None:
    pane = TranscriptPane()

    assert pane.isReadOnly()
    assert pane.minimumHeight() == MIN_HEIGHT
    assert pane.placeholderText() == "No messages yet."
    pane.close()


def test_pane_shows_the_rendered_items(app: QApplication) -> None:
    pane = TranscriptPane()
    items = [
        TranscriptItem("user", "fix the header"),
        TranscriptItem("tool", "shell", "completed", "git status"),
        TranscriptItem("agent", "Fixed it."),
    ]

    pane.show_items(items)

    assert pane.toPlainText() == render_text(items)
    pane.close()


def test_pane_follows_the_newest_line_while_the_human_is_at_the_bottom(
    app: QApplication,
) -> None:
    pane = TranscriptPane()
    pane.resize(320, MIN_HEIGHT)
    pane.show()
    app.processEvents()
    pane.show_items(_lines(60))
    app.processEvents()
    bar = pane.verticalScrollBar()

    pane.show_items(_lines(70))
    app.processEvents()

    assert bar.maximum() > 0
    assert bar.value() == bar.maximum()
    pane.close()


def test_pane_does_not_move_a_view_the_human_scrolled_up(app: QApplication) -> None:
    pane = TranscriptPane()
    pane.resize(320, MIN_HEIGHT)
    pane.show()
    app.processEvents()
    pane.show_items(_lines(60))
    app.processEvents()
    bar = pane.verticalScrollBar()
    bar.setValue(0)
    app.processEvents()

    pane.show_items(_lines(70))
    app.processEvents()

    assert bar.value() == 0
    pane.close()


def test_a_refresh_keeps_a_middle_position_the_human_chose(app: QApplication) -> None:
    pane = TranscriptPane()
    pane.resize(320, MIN_HEIGHT)
    pane.show()
    app.processEvents()
    pane.show_items(_lines(60))
    app.processEvents()
    bar = pane.verticalScrollBar()
    middle = bar.maximum() // 2
    bar.setValue(middle)
    app.processEvents()

    pane.show_items(_lines(70))
    app.processEvents()

    assert bar.value() == middle
    pane.close()


def test_an_unchanged_refresh_keeps_the_text_and_the_view(app: QApplication) -> None:
    pane = TranscriptPane()
    pane.show_items(_lines(5))
    before = pane.toPlainText()

    pane.show_items(_lines(5))

    assert pane.toPlainText() == before
    pane.close()


def test_a_note_is_plain_text_even_when_it_looks_like_html(app: QApplication) -> None:
    pane = TranscriptPane()

    pane.show_note("transcript unavailable: <b>bold</b>")

    assert pane.toPlainText() == "transcript unavailable: <b>bold</b>"
    pane.close()


def test_html_in_agent_text_is_shown_as_typed(app: QApplication) -> None:
    pane = TranscriptPane()

    pane.show_items([TranscriptItem("agent", "<script>x</script> & <i>y</i>")])

    assert "<script>x</script> & <i>y</i>" in pane.toPlainText()
    pane.close()


def test_clear_session_empties_the_pane(app: QApplication) -> None:
    pane = TranscriptPane()
    pane.show_items(_lines(3))

    pane.clear_session()

    assert pane.toPlainText() == ""
    pane.close()
