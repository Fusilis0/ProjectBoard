# SPEC: FOUNDATION-04 - Refresh control so the board reloads task state on demand without restarting the window

> Owner: architect. Build starts only after `/approve FOUNDATION-04`.
> Chosen by the human (2026-10-21): manual button only. No auto-refresh.

## Goal

The window is a snapshot of `aiw --json` taken at launch. When another session moves a task to
`in_review`, `done`, or `blocked`, the open board keeps showing the old status until the process is
restarted. Add a **Refresh** button that re-reads every project through the existing read model and
re-renders the window in place, keeping the human's place on screen.

## Contract

- `MainWindow.refresh_button: QPushButton` is the control; its label is `Refresh`. It lives in the
  top bar next to the project selector. Tests and the UI address it by that attribute.
- `Board.refresh()` keeps its current signature and meaning: replace `states` from `load_all(...)`,
  raise `DiscoveryError` when the root cannot be read. `Board` stays the only data source (A2); the
  view never runs `aiw` and never opens `.agentic/` files itself.
- `MainWindow.__init__(board, refresh=True)` keeps its signature and its single initial refresh, so
  `__main__.py` is untouched.
- No change to the kit, the `TASK.yaml` schema, the CLI, or any command string.
- Refresh is a read. It calls `Board.refresh()` and nothing else that mutates: no `aiw status`,
  no `aiw close`, no file write, no `.agentic/config.yaml` access.

## Acceptance criteria

1. The top bar contains a `Refresh` button reachable as `window.refresh_button`, and clicking it
   calls `Board.refresh()` exactly once.
2. After a successful click the window re-renders from the refreshed board without a restart: the
   project selector, the project tree, the "Waiting on me" inbox, the banner/detail pane and the
   status label all reflect the new data. An updated `status` is visible in the row after one click.
3. After a successful refresh the status label communicates both facts in readable text: the board
   is read-only, and when it last refreshed (`read-only` and `refreshed` appear in the label). When
   any project reports a warning, that warning text still appears in the label, as it does today.
4. The selected project is preserved by name across a refresh when that project still exists; when
   it has disappeared, the selection falls back to the first project and the window stays usable.
5. A task selected in the active tab is preserved by id across a refresh when it still exists; when
   it no longer exists, the selection clears and the banner returns to `Select a task` rather than
   showing a stale action.
6. If `Board.refresh()` raises `DiscoveryError` (root removed or unreadable), the click does not
   escape as an exception: the status label shows `refresh failed: <reason>` and the rows already on
   screen are left in place, so a transient failure never empties the board.
7. Refresh performs no write: nothing under any `.agentic/` tree changes, and no `aiw` mutating
   subcommand is invoked. Before/after hashes of the projects are identical (V4 evidence).
8. Tests are deterministic and cover at least three cases: a successful refresh that changes a
   status and updates the label; a selected task that disappears across a refresh; a refresh that
   raises `DiscoveryError` and keeps the previous rows. `Board.refresh()` replacing `states` has a
   unit test in `tests/test_model.py`.
9. No timer, thread, file watcher, or automatic re-read is added. Data is re-read only on click.

## Out of scope

- Auto-refresh, polling intervals, file-system watchers, and a "live" indicator.
- Keyboard shortcuts (F5 / Ctrl+R) — a follow-up if wanted.
- Changes to `__main__.py`, the kit's `aiw`, the read-model fields, or any write surface
  (approve / block / verify / accept / close).
- Preserving scroll position or expand/collapse state; `expandAll()` stays as it is.
- Rendering `CONTEXT.md`, SPEC text, or run-log tails — unchanged from FOUNDATION-03.

## Files expected

- src/projectboard/app.py
- src/projectboard/model.py
- tests/test_app_smoke.py
- tests/test_model.py

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
  <!-- internal | user-visible. `user-visible` FORCES your V4 gate. It can raise the
       gate, never lower it; the file list decides the rest. -->
- Manual (V4):
  1. `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects` opens the board.
  2. In another terminal, move a task in a *different* project to a new status via `aiw status`
     (e.g. `specced` → `approved`) and add a warnable condition if convenient.
  3. Click **Refresh**. The row's status changes in place, the project selection and the selected
     task (if still present) are kept, and the status label shows `read-only` and `refreshed`.
  4. Select a task, then remove its directory from the read (or refresh after closing it in the
     kit). The selection clears, the banner returns to `Select a task`, and nothing crashes.
  5. Hash the `.agentic` trees of every project before and after the session; the hashes match.

## Risks / unknowns

- `_populate()` rebuilds the selector and both trees, which discards selection. Restoring it needs
  `findText`/id lookup and must tolerate "not found" (`-1`, `None`) without an error dialog.
- The `FakeBoard` in `tests/test_app_smoke.py` currently has a no-op `refresh()`. The tests need a
  fake whose `refresh()` actually replaces `states`; do not reach for `sleep` or wall-clock
  assertions (T2). The clock text in the label is asserted by substring, never by value.
- A synchronous refresh blocks the UI while `aiw` runs per project. Acceptable at this scale;
  making it asynchronous is out of scope and would add a thread for no user-visible gain.
- `DiscoveryError` is the only expected failure. Do not catch `Exception`; unexpected errors should
  still surface and reach the verifier.

## Open questions

- None. Manual-only was chosen by the human on 2026-10-21.
