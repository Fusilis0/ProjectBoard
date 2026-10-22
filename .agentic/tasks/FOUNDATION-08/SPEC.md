# SPEC: FOUNDATION-08 - Close: typed task-ID confirmation over the kit's DoD preconditions, executed by aiw close

> Owner: architect. Build starts only after `/approve FOUNDATION-08`.
> Depends on FOUNDATION-06 (action layer, job) and FOUNDATION-07 (accept). Decisions:
> `DECISIONS.md` 2026-10-21 "Actions run through aiw, in a separate layer, with the gates intact".

## Goal

Closing is the one transition that carries human acceptance. The board may offer it only as a
deliberate, typed act: it renders what `aiw show --json` says about the task, states what the kit
requires, and requires the human to type the task ID. It then runs `aiw close <ID> --yes` — the
kit's own preconditions are the authority and are re-checked by the kit on every call. The board
never closes an auto-gate task and never runs `aiw advance`.

`--yes` is used **only** because the kit's interactive `input("Close <ID>? [y/N]")` cannot be
answered from a GUI: with stdin inherited it would wait invisibly, and with stdin at EOF it declines.
The typed-ID dialog replaces that prompt and is stricter than `[y/N]`; `--yes` skips the prompt, not
the checks.

## Contract

### `src/projectboard/actions.py` (extend, Qt-free)

```python
def close_argv(project: Project, task_id: str) -> list[str]
def close_task(board: Board, task: Task, typed_id: str) -> ActionOutcome
```

- `close_argv` is exactly `aiw_command() + ["close", task_id, "--yes"]`.
- `close_task` refuses **before spawning** unless `typed_id.strip() == task.id`, returning
  `result.returncode is None`, `confirmed is False`,
  `summary == "close not sent · the typed id does not match <ID>"`.
- Otherwise: build argv → `run_action(..., timeout=DEFAULT_ACTION_TIMEOUT)` → `board.refresh()` →
  `board.detail(task)` → outcome. `confirmed` is `status_after == "done"`.
  `summary` is one of:
  - `close exited 0 · <ID> is done`
  - `close exited 0 · the kit did not close it (status <s>); see the output below`
  - `close exited <n> · the kit refused; see the output below`
  - `close did not run · <reason>`
- After this task the module's only command builders are `verify_argv`, `accept_argv`,
  `close_argv`. Nothing else is exposed — no `status`, `advance`, `sync`, `handoff`, `log`,
  `decision`, `new`, `route`, `ctx`, `verdict`.

### `src/projectboard/dialogs.py` (extend)

`CloseDialog(QDialog)` with attributes `body` (QLabel), `checklist` (QLabel, monospace plain text),
`id_label`, `id_field` (`QLineEdit`), `confirm` (`QPushButton`), `cancel` (`QPushButton`).

- Title: `Close <ID>?`
- Body:
  ```
  Project: <project>
  Task:    <ID> - <title>

  aiw re-checks every requirement below and refuses if one is unmet.
  Closing records your acceptance of the work. The board cannot undo it.
  ```
- `checklist` is built only from `aiw show --json` values (no board-computed verdicts), one row per
  line, columns aligned:
  ```
  status            <status>              required: in_review
  verification run  <last_run.path|none>  required: a recorded run
  run result        <last_run.result|unknown>  required: green, all tiers
  verifier verdict  <verdict|none>        required: pass, 0 blockers, 0 majors
  verdict run       <verifier_verdict.run|none>  required: the same run as above
  V4 acceptance     <at - note|not recorded>  required: recorded before close
  files             <n> file(s)           aiw checks the diff is inside them
  ```
- `id_label`: `Type the task ID to confirm:`
- `confirm` label `Close task`, disabled until `id_field.text().strip() == task.id`; `cancel` label
  `Cancel`, the default button; `id_field` starts empty; Esc rejects.
- The dialog does not decide anything: it shows values and collects the typed id.

### `src/projectboard/app.py`

- `close_button` ("Close task…") joins the action bar, after Accept.
- Enabled only when: a task is selected, its detail is loaded, `status == "in_review"` and
  `detail["gates"]["close"] == "human"`. Otherwise disabled with tooltip
  `the kit says: <next_action>` — including for auto-gate tasks, where the board never offers to
  close and never runs `advance`.
- Click → `CloseDialog` → on accept, the single-flight job runs
  `actions.close_task(board, task, typed_id)` off the GUI thread; the typed id is taken from the
  dialog field at confirm time.
- Same running state, report and `closeEvent` refusal as FOUNDATION-06/07; all three action buttons
  are mutually disabling.
- After completion the board re-renders from the refreshed state; a closed task appears under `DONE`
  and `action_status` reads `close exited 0 · <ID> is done`.

## Acceptance criteria

1. `close_argv` is exactly `aiw_command() + ["close", <id>, "--yes"]`; `actions` exposes exactly the
   command builders `verify_argv`, `accept_argv`, `close_argv` (test asserts the set of public
   `*_argv` / `*_task` names).
2. `close_task` with a mistyped id (wrong case, extra text, empty) does not call the runner and
   returns `close not sent · the typed id does not match <ID>`; whitespace around a correct id is
   accepted.
3. `CloseDialog` builds its checklist from a `show --json` payload: the test feeds a payload with a
   run path, `green`, `pass`, an acceptance note and three files, and asserts each value appears,
   plus `required: in_review` and `required: recorded before close`.
4. `confirm` is disabled for an empty field, for a wrong id and for a prefix of the id; it is enabled
   only for the exact id (whitespace stripped). `Cancel` is the default; Esc rejects.
5. `close_button` is disabled for `in_review` + auto gate, for any status other than `in_review`,
   for a missing detail and for no selection; it is enabled for `in_review` + human gate, even when
   acceptance is missing (the dialog shows `not recorded` and the kit will refuse).
6. Confirming a dialog with the right id starts exactly one job and calls `close_task` with the typed
   id; a refused close (exit 1) shows `exited 1 · the kit refused` plus the stderr tail, the detail
   is re-read, and the task still shows `in_review`.
7. A zero exit whose re-read status is not `done` is reported as `did not close it`, never as done.
8. On a simulated successful close the task row moves to the `DONE` group and `action_status`
   contains `is done`.
9. The board never calls `advance`: with an auto-gate task selected, the tooltip contains the kit's
   `next_action` and no action button is enabled.
10. Verify and Accept still work unchanged (their tests stay green).
11. V0, V1 and V2 green with a run log in `.agentic/runs/`.

## Out of scope

- Any undo, reopen or "unclose"; the board cannot reverse a close.
- Batch close, close-all, close on Enter without the typed id, keyboard shortcuts for Close,
  remembering an accepted id between tasks.
- Running `aiw advance` for auto-gate tasks. The board shows the command; the human runs it.
- Any direct edit of `TASK.yaml`, `LOG.md`, `EVIDENCE.md` or `transitions.jsonl`.
- Changes to `model.py` or the read model.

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
  <!-- Typing the id and closing is the human gate; only the human can perform and accept V4. -->
- Manual (V4):
  1. Use a real task in `in_review` with a green run, a passing verifier verdict **and** a recorded
     V4 acceptance (FOUNDATION-05 accepted through FOUNDATION-07 is the intended guinea pig).
  2. Select it, click `Close task…`. The checklist shows its status, run path, `green`, `pass`, the
     acceptance note and the file count. `Close task` is disabled.
  3. Type the wrong id — still disabled. Delete it, type the exact id — enabled. Press `Cancel`
     once and confirm the task is untouched (hash unchanged), then repeat and confirm.
  4. `TASK.yaml` now says `status: done`, `closed_by: "human:close"`; `LOG.md` has a
     `human | closed (done)` row; `transitions.jsonl` has the `in_review -> done (human accepted)`
     entry; the board shows the task under `DONE` and the report says `is done`.
  5. Pick a task that has a green run but **no** recorded acceptance. The dialog shows
     `not recorded`; type the id and confirm. `aiw` refuses with `V4 acceptance is not recorded`;
     the board reports `exited 1` and the reason, and the task stays `in_review`. This is the proof
     that the board did not turn the gate into a click.
  6. Pick an auto-gate task in `in_review`: `Close task…` is disabled and the tooltip shows the kit's
     `aiw advance …`. Run that in the terminal and hit Refresh; the board shows it done. The board
     never ran it.
  7. Hash every `.agentic` tree before and after; only the closed task's own files differ.

## Risks / unknowns

- **A stray click.** Mitigations, all required: the button only exists for `in_review` + human gate;
  the dialog shows the evidence; `Close task` is disabled until the exact id is typed; `Cancel` is
  the default and Esc works; no shortcut; one action at a time; the kit re-checks status, green run,
  verifier pass, blockers and acceptance; and `accept` must already be recorded before a close can
  succeed, so no single click can ever close a task.
- `--yes` is a real bypass of the kit's prompt. It is used only after the typed-id match, and a test
  must fail if `close_argv` is ever produced without it being paired with that check.
- `aiw close` prints a human-formatted DoD table. The board must not parse it: the report comes from
  the exit code and the re-read. The output tail is shown, never interpreted.
- Close uses git to compute the diff; a task closed from a dirty, unrelated tree is the kit's
  problem, not the board's. Do not add a git call.

## Open questions

- None.
