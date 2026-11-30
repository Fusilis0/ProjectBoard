"""The session transcript: a chat's messages as plain, ordered items.

This module is Qt-free and never touches the network or a file. ``control`` fetches the service's
rows and hands them here; the Chat tab's pane renders the text it returns. Reasoning, shell and
system messages are dropped, and a tool call keeps its name, status and a short input summary, never
its output body.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

SUMMARY_KEYS = ("command", "filePath", "path", "pattern", "description", "url", "query")
SUMMARY_LIMIT = 120
KIND_USER = "user"
KIND_AGENT = "agent"
KIND_TOOL = "tool"


@dataclass(frozen=True)
class TranscriptItem:
    """One line-group of the transcript: a human message, an agent message or a tool call."""

    kind: str
    text: str
    status: str = ""
    detail: str = ""


def summarize_input(value: Any) -> str:
    """A one-line summary of a tool's input, for the transcript's tool line."""
    if not isinstance(value, dict):
        return ""
    candidates = [value.get(key) for key in SUMMARY_KEYS]
    candidates.extend(value.values())
    for candidate in candidates:
        if isinstance(candidate, str) and candidate.strip():
            return _one_line(candidate)
    return ""


def _one_line(text: str) -> str:
    collapsed = " ".join(text.split())
    if len(collapsed) <= SUMMARY_LIMIT:
        return collapsed
    return collapsed[: SUMMARY_LIMIT - 3] + "..."


def _tool_item(part: dict[str, Any]) -> TranscriptItem | None:
    name = part.get("name")
    state = part.get("state")
    if not isinstance(name, str) or not name or not isinstance(state, dict):
        return None
    status = state.get("status")
    status_text = status if isinstance(status, str) else ""
    detail = summarize_input(state.get("input"))
    error = state.get("error")
    if status_text == "error" and isinstance(error, dict):
        message = error.get("message")
        if isinstance(message, str) and message.strip():
            detail = _one_line(message)
    return TranscriptItem(KIND_TOOL, name, status_text, detail)


def _assistant_items(row: dict[str, Any]) -> list[TranscriptItem]:
    content = row.get("content")
    if not isinstance(content, list):
        return []
    items: list[TranscriptItem] = []
    for part in content:
        if not isinstance(part, dict):
            continue
        if part.get("type") == "text":
            text = part.get("text")
            if isinstance(text, str) and text.strip():
                items.append(TranscriptItem(KIND_AGENT, text))
        elif part.get("type") == "tool":
            tool = _tool_item(part)
            if tool is not None:
                items.append(tool)
    return items


def _row_items(row: Any) -> list[TranscriptItem]:
    if not isinstance(row, dict):
        return []
    if row.get("type") == "user":
        text = row.get("text")
        return [TranscriptItem(KIND_USER, text)] if isinstance(text, str) and text.strip() else []
    if row.get("type") == "assistant":
        return _assistant_items(row)
    return []


def parse_messages(rows: Sequence[Any]) -> list[TranscriptItem]:
    """Turn the service's newest-first rows into oldest-first transcript items."""
    items: list[TranscriptItem] = []
    for row in reversed(list(rows)):
        items.extend(_row_items(row))
    return items


def render_text(items: Sequence[TranscriptItem]) -> str:
    """Plain text for the pane: a You/Agent block per message, one indented line per tool call."""
    lines: list[str] = []
    for item in items:
        if item.kind == KIND_TOOL:
            suffix = f" {item.detail}" if item.detail else ""
            lines.append(f"  > {item.text} [{item.status}]{suffix}")
            continue
        label = "You:" if item.kind == KIND_USER else "Agent:"
        lines.extend([label, item.text, ""])
    return "\n".join(lines).rstrip() + ("\n" if lines else "")
