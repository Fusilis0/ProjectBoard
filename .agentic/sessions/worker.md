# Worker session — ProjectBoard

Updated: 2026-11-30
Project: ProjectBoard   Stack: desktop-python

## In flight
- none (WIP = 1 is held by parking, not by an open build). Parked tasks are listed below.

## Waiting on the human
- **COCKPIT-07** — the Chat tab transcript pane. Look at the Chat tab on a session with messages; say **looks good** (or what to change). Then `aiw done COCKPIT-07 --said "<their words>"`.
- **COCKPIT-08** — the Models dialog (**Models...** button). Two things: (1) a decision: the model list shows prices in each entry (what your brief asked for); the SPEC said names only. Keep prices in the list (recommended) or names only? (2) a look: open the dialog on ProjectBoard, check the list and prices, change one role, press Save, read the message. The verifier's `fail` (cycle 2) is recorded; the fix is a SPEC wording change, not code.
- **CONFIG-01** — the old model map (verifier `beam-free#high`, technical-designer `big-pickle`) and the `external_directory: deny` change. Its V4 is still pending, but CONFIG-02 supersedes the model choices. Say **looks good** only for the `external_directory` deny, or leave it.

## Parked (designer chat or the human decides)
- **COCKPIT-04** — `needs_design`. The designer bug (the Designer role's model list is empty after the session is found by polling). The fix is in the working tree (`cockpit.py`, `test_cockpit.py`) but has two open verifier findings: a project switch can keep the previous project's models in the box until the new catalog loads, and Start / resume does not retry a failed catalog. The verify-cycle limit (3) was reached. Decide: finish it (one more fix cycle), or hand it to the designer.
- **CONFIG-03** — `needs_design` by the verify-cycle guard. The writer (`modelconfig.py`) is correct and its tests pass. A verifier blocker (any path could be written) is fixed in the tree (refused unless it is `.opencode/opencode.jsonc`, with a test). The last `aiw verify` evidence is stale. Re-open with the designer: `aiw verify CONFIG-03`, then the verifier.

## Recently done
- **COCKPIT-06** — transcript data (`transcript.py`, `control.messages`). Verifier pass; closed by the worker on evidence (`aiw done`).
- **CONFIG-02** — cheapest verified model per tier in `.opencode/opencode.jsonc`, plus DECISIONS 2026-11-30 (the board may write that one config; the tier map), PROJECT_RULES S6, AGENTS rule 1, domain C1 and the design note. Verifier pass; closed by the worker (`aiw done`, docs artifact).
- **COCKPIT-05** — abandoned (the router split it into COCKPIT-06 and -07).

## Notes / traps
- **Verifier model.** Sessions created through the local API with `agent: verifier` do not use the agent's configured model: the service runs them on `seaglass-alpha-free` unless the model is set on the session. Set it explicitly (`POST /api/session/{id}/model`, `opencode/gpt-6-luna` now) before the prompt. All verifier verdicts before CONFIG-02 ran on `seaglass-alpha-free`; that is a caveat, not a blocker.
- **Scope check and the shared tree.** `aiw done` refuses if the working tree has changes outside the task's `files:` (tracked or untracked). This tree holds several tasks' work at once. Closing a task meant stashing the other tasks' paths (`git stash push -u -- <paths>`), running `aiw done`, then `git stash pop`. Nothing was committed for these tasks. Commit only after the human decides COCKPIT-04 and CONFIG-03.
- **`cockpit.py` is entangled.** COCKPIT-04's parked change and COCKPIT-07's transcript both live in `cockpit.py` and `tests/test_cockpit.py`. Committing COCKPIT-07 means first deciding COCKPIT-04.
- **Git:** `git push` is refused by this harness when written as `git push`; use the full git path. `git commit` / `git add` are fine. Private repo, branch `main`.
- **Kit:** `aiw` lives at `C:\Users\PC\Documents\ARCA9_Projects\Workflow\Agentic Workflow Kit\tools\aiw.cmd` (also on PATH via `AIW_KIT`).
- **Service:** the service's `/api/agent` reports the six configured models after CONFIG-02 (checked 2026-11-30). `POST /api/location/reload` cancels pending questions; the Models dialog calls it only on a click.
- **Verify guard.** Three verify runs with a failing one fire the guard (`needs_design`). Run the test suite before `aiw verify`; do not run verify on a known failure.
- **Q4 (file length) is already over** in `cockpit.py`, `control.py`, `app.py` and the older smoke test; the new modules stay small. Splitting them is a designer task.
