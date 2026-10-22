# ROADMAP — ProjectBoard

Direction, not commitment. One line per item: `<ID> — <outcome>`, or `-` when the slot is empty.
Every item that becomes real work gets a `TASK.yaml` via `aiw new`; this file never holds state.

## Themes

- **Cross-project visibility.** The human's job spans projects; no terminal shows the whole queue in one view.
- **The exact ask.** The board's headline is what the human must look at or decide, in plain words — never a command.
- **Which chat holds the work.** Designer or worker, what it is doing, and what (if anything) is waiting on the human.
- **Read-only first.** The board must be habitually used before any write path exists (decided 2026-10-19).

## In flight (max 1)

- FOUNDATION-05 — fix the open verifier major (stale detail after refresh), re-verify, then ask the human to look at the detail pane

<!-- WIP = 1. When this list has one item, nothing else starts until it is done or blocked.
     Empty is the normal state right after closing a task. -->

## Now

- BOARD-V5 — read model and banner show the v5 ask ("look at X" / "waiting on you" / "both chats idle"), never command syntax; drop the old `next_action` rendering

## Next

- REFRESH-FAKE — `FakeBoard.refresh()` swaps in the refreshed states itself instead of tests mutating `states` before the click (FOUNDATION-04 verifier minor 1)
- STDOUT-DECODE — `load_project` turns undecodable `aiw` stdout into a per-project warning instead of raising `UnicodeDecodeError` (FOUNDATION-04 verifier minor 2)
- PLAINTEXT-LABELS — banner and status label set `PlainText`, like the detail pane, so kit text cannot render as rich text (FOUNDATION-04 verifier minor 3)

## Later

- REVIEW-MD — persist verifier findings to `REVIEW.md` (kit convention change, raised 2026-10-19)
- OBSERVE — show which session (designer/worker) holds each task and what it is waiting on, from `.agentic/sessions/`

## Not doing

- Any write surface — `verify`, `accept`, `close`, `approve` or `block` are never buttons (decided 2026-10-21, v5).
- `FOUNDATION-06` / `-07` / `-08` — the Verify / Accept / Close action layer. Abandoned: v5 moves every command to the agent; the human's acceptance is their words in chat.
- Parsing `TASK.yaml` directly from the board — the kit's `--json` is the contract.
- An `aiw board` terminal subcommand as the answer to "visualise" — the Phase 0 verdict was GUI.
- Cloud sync, accounts, notifications, mobile.
