# SPEC: COCKPIT-06 - Transcript data: a session's messages as plain text lines

## Goal

The Project tab shows only a task's title. The human needs the agent's own explanation of the work:
what it said and which tools it ran. This slice reads a session's messages from the local OpenCode
service and turns them into plain, ordered items the pane (COCKPIT-07) can show. It is read-only and
has no Qt in it.

## Contract

- `GET /api/session/{sessionID}/message?order=desc&limit=N` returns `{"data": [message...], "cursor":
  {...}}`, newest first. Verified on OpenCode 2.0.32 on 2026-11-30 (operation `session.message.list`).
- `projectboard.transcript` (new, Qt-free):
  - `TranscriptItem` (frozen dataclass): `kind` (`"user"`, `"agent"` or `"tool"`), `text` (the full
    text for user and agent; the tool name for tool), `status` (tool status: `streaming`, `running`,
    `completed` or `error`; empty otherwise), `detail` (one line: for a tool, a short summary of its
    input or its error message; empty otherwise).
  - `parse_messages(rows: list[Any]) -> list[TranscriptItem]`: takes the service rows as returned
    (newest first) and returns the items **oldest first**. It keeps `user` messages (their `text`),
    `assistant` text parts (`type == "text"`, non-empty `text`) and `tool` parts. It drops
    `reasoning` parts and every other message type. Malformed rows are skipped; it never raises.
  - `summarize_input(value: Any) -> str`: the first non-empty string among the keys `command`,
    `filePath`, `path`, `pattern`, `description`, `url`, `query`, else the first non-empty string value,
    else `""`. Newlines and runs of whitespace collapse to one space; the result is at most 120
    characters, ending with `...` when cut.
  - `render_text(items: Sequence[TranscriptItem]) -> str`: a `You:` or `Agent:` line followed by the
    text, with one blank line after each block; a tool is one indented line
    `  > <name> [<status>] <detail>` (the `detail` part is omitted when empty).
- `projectboard.control.Control.messages(session_id: str, limit: int = 80) -> list[TranscriptItem]`:
  `GET /api/session/{id}/message` with query `order=desc` and `limit=str(limit)`, then `parse_messages`.
  A non-list payload gives `[]`. A service error propagates as `ControlError`, as every other call does.
- Neither module logs, prints or stores anything. The service password is not involved.

## Acceptance criteria

1. `parse_messages` returns oldest-first items for user text, assistant text and tool parts, each tool
   item with its name, its status and a one-line input summary.
2. Reasoning parts and non-user/assistant messages (for example `shell`, `model-switched`) produce no
   items.
3. A tool with `state.status == "error"` has status `error` and its error message as `detail`.
4. Malformed input (a non-dict row, a missing `content`, a non-string `text`) is skipped; no exception.
5. `summarize_input` picks `command` before other keys, collapses newlines and truncates at 120
   characters with `...`.
6. `render_text` gives the `You:` / `Agent:` blocks and the `  > name [status] detail` tool line, and
   omits the detail part when it is empty.
7. `Control.messages` sends `GET /api/session/ses_1/message` with `{"order": "desc", "limit": "80"}`
   and returns the parsed items; an empty payload gives `[]`; a transport `ControlError` propagates.
8. `projectboard.transcript` and `projectboard.control` do not import PySide6 or PyQt (a test checks
   the source).
9. Tests use synthetic rows and a fake transport only: no socket, no real session, no secret, no
   wall-clock.
10. `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .` and
    `python -m mypy src` are green.
11. `docs/design/cockpit.md` records the message endpoint, the item rules, and that the transcript shows
    the latest N messages (not a history browser).

## Out of scope

The Qt pane, scrolling and polling wiring (COCKPIT-07); paging back past the newest N messages;
reasoning text; shell, compaction, model-switch, skill and system messages; token or cost figures;
any write to the service.

## Files expected

- src/projectboard/transcript.py
- src/projectboard/control.py
- tests/test_transcript.py
- tests/test_control.py
- docs/design/cockpit.md

## Verification

- Tiers: v0, v1, v2
- Artifact: internal (no visible result; the pane that shows it is COCKPIT-07)

## Risks / unknowns

- A session can hold large tool outputs; this slice keeps only the name, status and a short input
  summary, never the output body.
- Message shapes can grow new part types; unknown parts are skipped, not rendered.

## Open questions

- (none)
