# SPEC: FOUNDATION-06 - Action layer plus Verify: run aiw verify from the board behind an explicit confirmation

> Owner: architect. Build starts only after `/approve FOUNDATION-06`.
> Decisions: `DECISIONS.md` 2026-10-21 "Actions run through aiw, in a separate layer, with the gates
> intact" (supersedes the 2026-10-19 no-write-surface entry).
> This is the first write path. `type: contract` is deliberate: it is the interface every later
> action reuses, and it reverses a stated domain invariant. Read-model types are **unchanged** (A1
> is not mechanically triggered; the human gate is).

## Goal

The human wants to close the loop without leaving the board. This task adds the **action layer** and
exactly one action: **Verify**. Nothing else mutates.

`aiw verify` is not a human gate; it is evidence. It runs the project's pipeline, writes a run log
and lets the kit move the task's status (`in_review` on green, `in_progress` / `needs_design` on
failure). The board must say that before running it, must not present the result as acceptance, and
must report the outcome **from a re-read of `aiw show --json`**, never from the exit code or from
parsed human-formatted output.

## Contract

### `src/projectboard/actions.py` (new, Qt-free, the only writer)

```python
DEFAULT_ACTION_TIMEOUT = 20.0     # accept/close; verify passes timeout=None
OUTPUT_LIMIT = 64 * 1024          # last 64 KiB of combined output, marker line when cut

@dataclass(frozen=True)
class ActionResult:
    command: tuple[str, ...]      # what was executed, argv only
    returncode: int | None        # None when it did not run (timeout / OSError)
    timed_out: bool
    output: str                   # combined stdout + stderr (stdout first), bounded

@dataclass(frozen=True)
class ActionOutcome:
    action: str                   # "verify"
    result: ActionResult
    status_after: str             # task status after board.refresh(), "" if gone
    confirmed: bool               # the kit recorded evidence, see below
    summary: str                  # one plain sentence, generated here, not in the view

def verify_argv(project: Project, task_id: str) -> list[str]
def run_action(argv: Sequence[str], cwd: Path, timeout: float | None) -> ActionResult
def verify_task(board: Board, task: Task) -> ActionOutcome   # blocking; call off the GUI thread
```

- `verify_argv` is exactly `aiw_command() + ["verify", task_id]` — no `--tier` (always the full
  pipeline), no `--yes`, no other subcommand token. `task_id` comes from the read model, never from
  a text field.
- `run_action` uses `subprocess.run(argv, cwd=cwd, stdin=subprocess.DEVNULL,
  capture_output=True, text=True, timeout=timeout, check=False)`; never `shell=True`; env inherited
  unchanged; the board writes no file of its own and logs nothing to disk (D3).
- `verify_task` sequence: build argv → `run_action(..., timeout=None)` → `board.refresh()` →
  `board.detail(task)` → build `status_after`, `confirmed`, `summary`. `confirmed` is
  `bool(detail.get("last_run", {}).get("path"))` — the kit wrote a run log for this task.
  `summary` is one of:
  - `verify exited 0 · <ID> is now <status> · run <path> (<result>)`
  - `verify exited 0 · <ID> is now <status> · no run log recorded`
  - `verify exited <n> · the kit refused; see the output below`
  - `verify did not run · <reason>` (OSError / timeout)
- `actions.py` does not import PySide6, does not parse `TASK.yaml`, and exposes no other command.

### `src/projectboard/dialogs.py` (new, view-only widgets, no decisions)

`VerifyDialog(QDialog)` renders the exact text below and returns accepted/rejected. It does not run
anything. Public attributes for the tests: `body` (QLabel), `confirm` (QPushButton), `cancel`
(QPushButton).

- Title: `Run verify for <ID>?`
- Body (line breaks as shown):
  ```
  Project: <project>
  Task:    <ID> - <title>
  Status:  <status>

  This runs the project's verification pipeline in <project> once and lets aiw record the result.
  It writes a run log under .agentic/runs/ and may change the task's status.

  It does not accept the work, does not close the task, and does not replace the verifier's verdict.
  The board re-reads the task when the run finishes.
  ```
- Buttons: `Run verify` and `Cancel`. `Cancel` is the default button; `Run verify` is not the
  default and has no shortcut. Esc rejects.

### `src/projectboard/app.py`

- New `action_bar` under the banner row: `verify_button` ("Verify…"), `action_status` (QLabel),
  `action_output` (read-only `QPlainTextEdit`, hidden until the first action finishes).
- `verify_button` is enabled only when a task is selected and its status is `in_progress` or
  `verifying`. When disabled it carries a tooltip `the kit says: <next_action>` — the kit's string,
  verbatim (A3).
- Clicking it opens `VerifyDialog`; only `Accepted` starts the job.
- The job runs `actions.verify_task(board, task)` on `QThreadPool.globalInstance()` (never on the
  GUI thread). While it runs: `action_status` is `verify running for <ID>… (this can take minutes)`,
  `refresh_button` and all action buttons are disabled, and the window stays responsive.
- The job wrapper catches every exception: `action_status` becomes
  `action failed: <ExceptionType>: <message>`, the controls are re-enabled, and nothing is re-raised
  into the event loop (a failed job must never leave the window stuck in "running").
- On completion: re-render from the refreshed board (`_populate`, `_update_status`,
  `_restore_place`), set `action_status` to `outcome.summary`, fill `action_output` with
  `$ <command joined by single spaces>` then the last 25 lines of `outcome.output`, and re-enable
  the buttons from the new task status. No second `Board.refresh()` — the job already refreshed.
- `closeEvent` while an action is running: `event.ignore()`, `action_status` =
  `An action is running (<ID>, verify). The board will not kill a pipeline; wait for it to finish.`
- The status label keeps `read-only` for the view and adds the write path's scope:
  it must contain both `read-only` and `actions: aiw only`.
- Nothing else in the window may invoke a mutating command; `advance`, `status`, `sync`, `handoff`,
  `log`, `decision` and `close` are not reachable from this task.

## Acceptance criteria

1. `verify_argv` returns exactly `aiw_command() + ["verify", <id>]` for a project and task id
   (unit test), with no `--tier`, no `--yes` and no other subcommand.
2. `run_action` returns `returncode == 0` and the child's stdout for a fake script that exits 0;
   `returncode == 3` and the stderr text for a fake that fails; `timed_out is True`,
   `returncode is None` for a fake that outlives a short `timeout`; `returncode is None` with an
   `OSError` message for a missing executable. No Qt needed in these tests.
3. Output is bounded: a fake printing more than `OUTPUT_LIMIT` bytes yields `output` ≤ ~64 KiB plus
   a `[output truncated]` marker, and the tail (not the head) is kept.
4. `run_action` never shells out: the fake child receives its arguments exactly as given, including
   one argument containing spaces.
5. `VerifyDialog` shows the exact title and body strings above (substrings: the id, the project,
   `does not accept the work`), `Cancel` is the default button, `Run verify` is not, and Esc
   rejects the dialog (constructed directly in a test, not through the window).
6. `verify_button` is disabled with the kit's `next_action` in its tooltip when the selected task is
   `in_review`, `approved`, `done`, `draft`, `specced`, `blocked` or `needs_design`, and enabled for
   `in_progress` and `verifying`; disabled with no selection.
7. Cancelling the dialog runs nothing: `verify_task` is not called and no button is disabled.
8. Confirming starts exactly one job; while it is blocked (fake `verify_task` waiting on a
   `threading.Event`) the buttons and Refresh are disabled, `action_status` contains
   `verify running`, and the window still processes events; after release, `action_status` equals
   the fake outcome's `summary`, the board re-renders from the refreshed state, and buttons are
   re-enabled according to the new status. Deterministic: event-driven, no sleeps, no clock (T2).
9. A non-zero result is reported as a refusal, not a success: `summary` and `action_output` contain
   `exited 3` and the child's stderr tail, and neither the summary nor the label contains `green` or
   `accepted`.
10. A verify whose tiers fail but exits 0 is reported from the re-read: with `status_after ==
    "in_progress"` and `last_run.result == "fail"`, `action_status` contains `in_progress` and does
    not contain `green`.
11. Closing the window while a job is running is refused with the exact wording above; the window
    stays open.
12. The status label contains `read-only` and `actions: aiw only`; the old label assertions in
    `tests/test_app_smoke.py` stay green.
13. A job that raises is reported, not swallowed: with a fake `verify_task` raising `RuntimeError`,
    `action_status` contains `action failed: RuntimeError` and the action buttons are enabled again.
14. The board writes nothing itself: no file is created or modified by `projectboard` in this task
    other than through the `aiw` child. V4 hashes prove it.
15. V0, V1 and V2 green with a run log in `.agentic/runs/`.

## Out of scope

- Accept and Close (FOUNDATION-07, FOUNDATION-08). `actions.py` must not contain their argv
  builders yet.
- `aiw status`, `aiw sync`, `aiw advance`, `aiw handoff`, `aiw log`, `aiw decision`, `aiw new`,
  `aiw route`, `aiw ctx`, `aiw verdict` — none of them is reachable from the board, now or later,
  without a new decision.
- Streaming output live, cancelling/killing a running pipeline, progress bars, per-tier buttons.
- Any change to `model.py`, the read-model types, the detail pane's fields, or `Board`'s surface.
- Auto-running anything: no verify on selection, on refresh, on timer or on launch.
- Keyboard shortcuts for actions.

## Files expected

- src/projectboard/actions.py
- src/projectboard/dialogs.py
- src/projectboard/app.py
- tests/test_actions.py
- tests/test_dialogs.py
- tests/test_app_actions.py

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
  <!-- A human must see the dialog, the running state and the report; that is the point of the task. -->
- Manual (V4):
  1. `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects`, open the board.
  2. Select an `in_progress` task with a real pipeline. Its `Verify…` button is enabled; selecting
     an `in_review` task disables it and the tooltip shows the kit's next action word for word.
  3. Click `Verify…`, read the dialog, press `Cancel`. Nothing runs: hash the projects' `.agentic`
     trees before and after — identical.
  4. Click `Verify…` → `Run verify`. While it runs, drag the window and switch tabs (it stays
     responsive), buttons and Refresh are disabled, and the status line says a verify is running.
  5. When it finishes: a new `.agentic/runs/<ID>-*.log` exists, the task row shows the status the kit
     recorded (`in_review`, or `in_progress`/`needs_design` if a tier failed), and the detail pane
     shows the new `last run`. The report line states the exit code, the status and the run path.
  6. Run it once on a task whose pipeline fails. The report shows `exited <n>` (or the fail result),
     the tail of the output, and no claim of green/accepted.
  7. Try `aiw accept`/`aiw close`/`aiw advance` anywhere in the UI: they are not present. Only the
     terminal can do them at this point.
  8. Hash the rest of each project (everything except `.agentic/runs/**` and the verified task's
     `TASK.yaml`/`LOG.md`/`EVIDENCE.md`/`transitions.jsonl`): unchanged.

## Risks / unknowns

- Verify increments `verify_cycles`, and three failed cycles make the kit set `needs_design`. The
  status gate (`in_progress`/`verifying` only) plus the dialog plus a non-default button is the
  mitigation; the board must never add a "verify all" or a keyboard shortcut.
- `aiw verify` can run for minutes. There is no cancel in v1 (killing it would leave a half-written
  run log), so `closeEvent` refuses while it runs; the human can end the process if it is truly
  stuck, and the child `aiw` keeps running on Windows.
- `verify_task` calls `board.refresh()` from the worker thread while the GUI thread may serve a
  detail load. `Board.refresh` assigns `states` in one statement and clears the memo; worst case a
  concurrent detail read returns pre-refresh data for the task it is already showing, and the
  re-render requests it again. Do not add locks or a second refresh on the GUI thread.
- `verify` with `timeout=None` is deliberate: a fixed number would kill a legitimate pipeline. The
  kit bounds nothing, so a hung child means the board cannot be closed cleanly.
- `app.py` is 274 lines; `Q4` caps files at 400. If the action bar pushes it over, move `ActionBar`
  into `dialogs.py` without changing behaviour.

## Open questions

- None. Which commands exist is decided here, not by the builder (S3).
