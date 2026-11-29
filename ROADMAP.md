# ROADMAP — ProjectBoard

Direction, not commitment. One line per item: `<ID> — <outcome>`, or `-` when the slot is empty.
Every item that becomes real work gets a `TASK.yaml` via `aiw new`; this file never holds state.

## Themes

- **Cross-project visibility.** The human's job spans projects; no terminal shows the whole queue in one view.
- **The exact ask.** The board's headline is what the human must look at or decide, in plain words — never a command.
- **Which chat holds the work.** Designer or worker, what it is doing, and what (if anything) is waiting on the human.
- **Read-only over project state, with a local chat client.** The board may send prompts and answer forms through the local OpenCode service, but it never runs `aiw` writes and never records acceptance (decided 2026-11-29).

## In flight (max 1)

- COCKPIT-01 — record the chat-client boundary, design note, domain invariants and rule updates

<!-- WIP = 1. When this list has one item, nothing else starts until it is done or blocked.
     Empty is the normal state right after closing a task. -->

## Now

- COCKPIT-02 — Qt-free local OpenCode client: service discovery, sessions, prompts, forms, agent/model, interrupt
- COCKPIT-03 — Chat tab: prompt box, status, prompt buttons, option buttons, looks-good prefill
- BOARD-V5 — read model and banner show the v5 ask ("look at X" / "waiting on you" / "both chats idle"), never command syntax; drop the old `next_action` rendering

## Next

- DRAIN-E2E — run one real task through worker -> verifier -> done on the upgraded kit, then record the first end-to-end drain evidence
- REFRESH-FAKE — `FakeBoard.refresh()` swaps in the refreshed states itself instead of tests mutating `states` before the click (FOUNDATION-04 verifier minor 1)
- STDOUT-DECODE — `load_project` turns undecodable `aiw` stdout into a per-project warning instead of raising `UnicodeDecodeError` (FOUNDATION-04 verifier minor 2)
- PLAINTEXT-LABELS — banner and status label set `PlainText`, like the detail pane, so kit text cannot render as rich text (FOUNDATION-04 verifier minor 3)

## Later

- REVIEW-MD — persist verifier findings to `REVIEW.md` (kit convention change, raised 2026-10-19)
- OBSERVE — show which session (designer/worker) holds each task and what it is waiting on; the live Chat tab covers board-created sessions, while `.agentic/sessions/` remains the source for chats made outside the board

## Not doing

- Any `aiw` write surface — `verify`, `accept`, `close`, `approve` or `block` are never buttons (decided 2026-10-21, v5). The local chat client is not an `aiw` action (decided 2026-11-29).
- `FOUNDATION-06` / `-07` / `-08` — the Verify / Accept / Close action layer. Abandoned: v5 moves every command to the agent; the human's acceptance is their words in chat.
- Parsing `TASK.yaml` directly from the board — the kit's `--json` is the contract.
- An `aiw board` terminal subcommand as the answer to "visualise" — the Phase 0 verdict was GUI.
- Cloud sync, accounts, notifications, mobile.
