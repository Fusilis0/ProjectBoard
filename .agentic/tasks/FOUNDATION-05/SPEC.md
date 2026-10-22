# SPEC: FOUNDATION-05 - Detail pane loads off the GUI thread with a refresh-scoped cache so selecting a task never freezes

> Owner: architect. Build starts only after `/approve FOUNDATION-05`.
> Decisions: `DECISIONS.md` 2026-10-21 "Detail loading: off the GUI thread plus a refresh-scoped cache".

## Goal

Selecting a task must never block the window. Measured in this tree (2026-10-21, this machine,
2 projects / 12 tasks): `MainWindow._show_task` costs 202–215 ms, of which the detail text costs
0.01 ms and `Board.detail` (one `aiw show --json` subprocess) costs the rest. The human reports
multi-second freezes that this measurement does not reproduce, so the fix must remove the blocking
structurally and leave a number to check afterwards — not tune a number.

Selection paints the banner from the row already in memory. The detail pane fills from a background
load, and the same task is never fetched twice between two `Refresh` clicks.

## Contract

- `Board.detail(task) -> dict[str, Any]` keeps its signature and its meaning: the kit's
  `aiw show <ID> --json` task object, `{}` when the kit cannot answer. It gains one documented
  behaviour: results are **memoized per `(project, task id)` until `Board.refresh()`**, which is the only
  invalidation point. Failures (`{}`) are never memoized.
- `Board`'s public surface does not change: no new public method, attribute, type or signature. The
  memo is private. A1 is therefore **not** triggered and this task is not `type: contract`; the
  behaviour change is recorded in `DECISIONS.md` instead.
- The read model stays the only thing that runs `aiw` (A2): every `aiw show` call is still
  `model.load_detail`, reached through `Board.detail`. `app.py` never builds a command and never
  spawns a process; it only schedules `board.detail(task)` on a worker.
- `MainWindow._show_task(task)` order is fixed: set `_current_action` and the banner, set the detail
  pane to the loading text, *then* request the detail. No subprocess may start before the banner text
  is set. The two fixed strings are `loading detail…` (while a request is outstanding) and
  `detail unavailable — Refresh to retry` (the kit returned `{}`).
- Every detail request carries a token (monotonic per window) and is applied only when the token is
  still current **and** `(task.project, task.id)` is still the selected row. A result that fails
  either check is dropped silently — it may never overwrite the banner or the pane.
- `Board.refresh()` is still synchronous and unchanged; it invalidates the memo, so the restored
  selection re-reads exactly once.
- No `QTimer`, no `startTimer`, no polling loop, no file watcher: detail is requested only on
  selection, on selection restore and on refresh-restore.

## Latency budget (the number the task is judged by)

- Selection → banner/tree repaint: **≤ 50 ms p95**, and structurally zero subprocess work first.
- Selection → detail text, cache hit: **≤ 50 ms p95**.
- Selection → detail text, cache miss (warm kit): **≤ 600 ms p95**, with visible loading text in
  between. Measured baseline today: 205 ms per `aiw show` on this machine.
- The GUI thread is never blocked by a selection for more than **50 ms**.

## Acceptance criteria

1. `Board.detail(task)` runs the kit **once** for two calls with no intervening `refresh()`
   (counting fake `aiw` in `tests/test_model.py`).
2. `Board.refresh()` clears the memo: after a refresh the next `detail()` call runs the kit again.
3. A failed detail (`{}` — non-zero exit, bad JSON or timeout) is not memoized: the next call retries.
4. Selecting a task sets the banner and clears the pane to the loading text **before** any detail
   call is made. Test: a fake board whose `detail` records, at the moment it is entered, both
   `window.banner.text()` and `window.detail.text()`, then blocks on a `threading.Event`. Those two
   recorded values must be the new task's banner and the loading text — that is the ordering proof.
   Release the event and spin `processEvents()` until the pane leaves the loading state, bounded by
   a fixed iteration count (no sleep, no wall-clock assertion — T2); then `detail_calls == 1`.
5. The detail call executes on a thread other than the GUI thread: the fake records
   `threading.get_ident()` and the test asserts it differs from the main thread's ident.
6. Out-of-order results cannot lie: with a fake board whose calls are released in reverse order
   (select A, select B, release B, release A), the banner and the pane always describe the most
   recently selected task; the late A result is discarded.
7. A refresh during a pending detail load discards the pending result: a result requested before
   the refresh is never shown after the re-render (fake board, same event mechanism).
8. Re-selecting the same task after its detail is cached shows the detail immediately and adds no
   kit call (`detail_calls` stays 1); after `Refresh` it adds exactly one.
9. When the kit cannot answer, the pane shows a text containing `detail unavailable` and the banner
   still shows the kit's `next_action` verbatim; no exception escapes the window.
10. `MainWindow` still closes without an exception when a detail load is in flight (job result for a
    destroyed window is ignored).
11. Existing behaviour is preserved: `Copy` copies `next_action`; `in_review` keeps
    `HUMAN_LABEL`; clearing the selection shows `Select a task`; all FOUNDATION-03/04 tests stay
    green with no weakening.
12. V0, V1 and V2 green with a run log in `.agentic/runs/`.

## Out of scope

- Making `Board.refresh()` / `aiw list` asynchronous — refresh stays synchronous (measured 407–425
  ms for this root). If V4 still shows a freeze, that is a new task, not a silent widening of this
  one.
- Changing `aiw_command()` or shortcutting the `cmd /c aiw` shim (measured 205 ms via the shim vs
  145 ms direct; a separate concern with its own Windows-portability risk).
- Preloading detail for every task during refresh (N subprocesses per refresh) or extending the
  kit's `list --json` payload (a kit change, human-owned).
- Any write surface, any new button, any change to the detail pane's layout or fields.
- Rendering run-log tails or SPEC text.

## Files expected

- src/projectboard/model.py
- src/projectboard/app.py
- tests/test_model.py
- tests/test_app_smoke.py

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
  <!-- The freeze is felt, not asserted: V4 is required and can only be performed by the human. -->
- Manual (V4):
  1. `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects` and open the board.
  2. In the **Project** tab, click five different tasks, then back and forth between two of them.
     The banner and the selected row change on the click; the pane shows `loading detail…` and then
     fills. Re-clicking a task whose detail is already shown is instant.
  3. With a stopwatch, time click → detail text five times on previously unselected tasks; record
     the median in the task's `LOG.md`. It must be ≤ 600 ms; any freeze longer than ~1 s is a fail
     and the task goes back to the architect.
  4. Simulate a slow kit: create `<TEMP>\slow-kit\tools\aiw.py` like this —
     `import json, sys, time; time.sleep(3); print(json.dumps({"task": {"files": ["STUB-" + sys.argv[2]]}}))`
     — set `AIW_KIT=<TEMP>\slow-kit` and relaunch. Click A, then B, then C quickly. The banner
     repaints on every click, the pane shows the loading text, and when the results land the pane
     shows only **C**'s stub — never A's or B's. No freeze, no crash.
  5. Click **Refresh** after changing a task's status in another terminal (`aiw status ...`): the
     restored selection shows the new status and re-reads the detail once (no stale `last run`).
  6. Hash every `.agentic` tree under the root before and after the session; the hashes match.

## Risks / unknowns

- The reported multi-second freeze was **not** reproduced here (205–225 ms per detail call, 20
  samples). The most likely causes are a cold first spawn, machine load, or a root with more
  projects than the two measured. V4 step 3 is the arbitration: if the number is still large, the
  remaining suspects are the synchronous refresh and the `cmd /c` shim, each with its own task.
- Qt's `QThreadPool` waits for running jobs at exit. A hung `aiw show` is bounded by
  `load_detail`'s 20 s timeout, so closing the window can delay exit by up to that bound.
- `tests/test_app_smoke.py`'s `FakeBoard.detail` is synchronous. The new tests need a fake that can
  block and record thread identity; do not introduce `sleep`/`QTest.qWait` with a real duration. Use
  a `threading.Event` for the worker hand-off and a bounded `processEvents()` spin to drain the
  queued result (a fixed iteration cap, never a wall-clock assertion).
- Memoizing makes `detail()` a snapshot: kit changes made outside the board are visible only after
  `Refresh`. That is the documented contract and matches FOUNDATION-04.

## Open questions

- None for the build. (Open for the human: whether a still-large V4 number is worth a follow-up
  asynchronous-refresh task; not part of this SPEC.)
