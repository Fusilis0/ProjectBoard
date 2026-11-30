"""Tests for the transcript parser and renderer.

The rows are synthetic and shaped like the service's ``SessionMessagesResponse`` (newest first).
Nothing here needs Qt, a socket or a real session.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from projectboard import transcript
from projectboard.transcript import TranscriptItem, parse_messages, render_text, summarize_input


def _user(text: str) -> dict[str, Any]:
    return {"id": "msg_u", "type": "user", "text": text}


def _assistant(*parts: Any) -> dict[str, Any]:
    return {"id": "msg_a", "type": "assistant", "content": list(parts)}


def _tool(name: str, status: str, input_: Any, error: Any = None) -> dict[str, Any]:
    state: dict[str, Any] = {"status": status, "input": input_}
    if error is not None:
        state["error"] = error
    return {"type": "tool", "id": f"tool_{name}", "name": name, "state": state}


def test_parse_keeps_user_text_agent_text_and_tools_oldest_first() -> None:
    rows = [
        _assistant({"type": "text", "text": "Done, the tests pass."}),
        _assistant(_tool("shell", "completed", {"command": "python -m pytest -q"})),
        _user("fix the header"),
    ]

    items = parse_messages(rows)

    assert items == [
        TranscriptItem("user", "fix the header"),
        TranscriptItem("tool", "shell", "completed", "python -m pytest -q"),
        TranscriptItem("agent", "Done, the tests pass."),
    ]


def test_reasoning_and_other_message_types_produce_no_items() -> None:
    rows = [
        {"type": "shell", "command": "ls", "status": "exited"},
        {"type": "model-switched", "model": {"id": "x"}},
        _assistant({"type": "reasoning", "text": "private chain of thought"}),
    ]

    assert parse_messages(rows) == []


def test_a_tool_error_carries_its_message_as_detail() -> None:
    rows = [
        _assistant(
            _tool(
                "edit",
                "error",
                {"filePath": "src/app.py"},
                {"message": "old string not found"},
            )
        )
    ]

    items = parse_messages(rows)

    assert items == [TranscriptItem("tool", "edit", "error", "old string not found")]


def test_malformed_rows_are_skipped_and_never_raise() -> None:
    rows: list[Any] = [
        None,
        "not a dict",
        {"type": "user", "text": 42},
        {"type": "assistant", "content": "not a list"},
        {"type": "assistant", "content": [None, {"type": "tool", "name": "", "state": {}}]},
        _user("kept"),
    ]

    assert parse_messages(rows) == [TranscriptItem("user", "kept")]


def test_summarize_input_prefers_command_and_collapses_and_truncates() -> None:
    assert summarize_input({"path": "a.py", "command": "git status"}) == "git status"
    assert summarize_input({"command": "line one\n\n   line two"}) == "line one line two"
    long = summarize_input({"command": "x" * 300})
    assert len(long) == transcript.SUMMARY_LIMIT
    assert long.endswith("...")
    assert summarize_input("not a dict") == ""


def test_render_text_gives_you_and_agent_blocks_and_tool_lines() -> None:
    items = [
        TranscriptItem("user", "fix the header"),
        TranscriptItem("tool", "shell", "completed", "git status"),
        TranscriptItem("tool", "read", "running", ""),
        TranscriptItem("agent", "Fixed it."),
    ]

    assert render_text(items) == (
        "You:\nfix the header\n\n"
        "  > shell [completed] git status\n"
        "  > read [running]\n"
        "Agent:\nFixed it.\n"
    )


def test_render_text_of_nothing_is_empty() -> None:
    assert render_text([]) == ""


def test_transcript_module_has_no_qt_import() -> None:
    source = Path(transcript.__file__).read_text(encoding="utf-8")

    assert "PySide6" not in source
    assert "PyQt" not in source
