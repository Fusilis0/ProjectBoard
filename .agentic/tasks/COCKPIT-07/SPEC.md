# SPEC: COCKPIT-07 - Chat tab transcript pane: scrollable, follows the newest, refreshed with the poll

## Goal

The Chat tab shows what the selected session is doing, in the agent's own words: the human's
messages, the agent's text and one line per tool call. The pane is read-only, scrolls, follows the
newest line, and refreshes with the existing poll. It uses the parser from COCKPIT-06.

## Contract

- `projectboard.transcript_pane.TranscriptPane(QPlainTextEdit)` (new): read-only, word-wrapped, plain
  text, with a minimum height of 140 px and the placeholder "No messages yet.".
  - `show_items(items)` renders `transcript.render_text(items)`. If the text is unchanged it does
    nothing. It moves the view to the newest line only when the human was at the bottom, or when the
    pane had no text yet. A refresh never moves a view the human scrolled up.
  - `show_note(text)` shows one plain line (for example `transcript unavailable: <reason>`).
  - `clear_session()` empties the pane.
- `projectboard.cockpit.CockpitPanel` adds the pane between the status lines and the prompt box, with
  a `Transcript` label above it. It is fed from the poll: after `_apply_poll` finds a session, it starts
  a `transcript` job with `control.messages(session.id)` on the worker, carrying the poll generation.
  A result is applied only if the generation is still the latest poll and the session is still the
  current one.
- A transcript failure is a note in the pane. The status line, the prompt and the forms keep working.
- When the session is missing for the selected role, or the project or role changes, the pane is
  cleared before the next result.
- The pane never interprets the agent's text as HTML or rich text.

## Acceptance criteria

1. The Chat tab has a Transcript pane between the status lines and the prompt box. It is read-only and
   scrollable.
2. After a poll, the pane shows the selected session's newest messages: the human's text, the agent's
   text, and one `  > <tool> [<status>] <detail>` line per tool call.
3. With the view at the bottom, a refresh with new messages keeps it at the bottom. With the view
   scrolled up, the same refresh leaves the view where it is.
4. A failing `messages` call shows `transcript unavailable: <reason>` in the pane; the status line
   still shows the session and the prompt still sends.
5. With no chat for the role, the pane is empty. Switching role or project clears it before the next
   result arrives.
6. A transcript result from an older poll, or for another session, is dropped.
7. Agent text containing HTML-like markup is shown as typed (plain text).
8. Tests use the fake control and offscreen Qt only: no network, no real session, no wall-clock.
9. The pane has word wrap and a 140 px minimum height, so it stays readable when the window is small.
10. `README.md` describes the transcript: what it shows, that it is the latest messages, and that it is
    read-only.
11. `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .` and
    `python -m mypy src` are green.
12. Human V4: start the board, open the Chat tab on a session with messages, and check the transcript
    reads well and follows the newest. The human says **looks good**.

## Out of scope

Paging back past the newest messages; reasoning text; copy, search or editing; changes to
`control.py` or `transcript.py` (COCKPIT-06); any write to the service or to `.agentic/`.

## Files expected

- src/projectboard/transcript_pane.py
- src/projectboard/cockpit.py
- tests/test_transcript_pane.py
- tests/test_cockpit.py
- README.md

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
- Manual (V4): start `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects`, open the
  Chat tab on a project whose worker or designer chat has messages, and check the transcript. Say
  **looks good** if it reads as the agent's own account and follows the newest line.

## Risks / unknowns

- Each poll (every 2 s) fetches the newest 80 messages. A long session may make the text large; the
  pane is only re-rendered when the text changes.
- The Chat tab is already tall. At small window sizes the transcript keeps its 140 px minimum and the
  rest of the tab scrolls or shrinks; the human checks this.

## Open questions

- (none)
