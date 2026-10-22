# SPEC: FOUNDATION-07 - Accept: record V4 acceptance from the board with a human-written note

> Owner: architect. Build starts only after `/approve FOUNDATION-07`.
> Depends on FOUNDATION-06 (action layer, action bar, job mechanism). Decisions:
> `DECISIONS.md` 2026-10-21 "Actions run through aiw, in a separate layer, with the gates intact".

## Goal

`aiw accept --note "..."` records the human's **V4 manual acceptance**. The board must collect a
note the human actually wrote, pass it to `aiw accept`, and report the result from a re-read. It
must not invent, prefill or template that note — the note is the evidence, and a generated note is
fake evidence.

Accept is not close. The dialog and the report say so, and the task stays `in_review` after a
successful accept.

## Contract

### `src/projectboard/actions.py` (extend, Qt-free)

```python
def accept_argv(project: Project, task_id: str, note: str, evidence: str = "") -> list[str]
def accept_task(board: Board, task: Task, note: str, evidence: str = "") -> ActionOutcome
```

- `accept_argv` is exactly `aiw_command() + ["accept", task_id, "--note", note]`, plus
  `["--evidence", evidence]` when `evidence.strip()` is non-empty. The note is one argv element —
  no shell quoting, no interpolation into a command string.
- `accept_task` refuses **before spawning** when `len(note.strip()) < 8`: it returns an
  `ActionOutcome` with `result.returncode is None`, `confirmed is False` and
  `summary == "accept not sent · the note must be at least 8 characters"`. The view's disabled
  button is not the only guard.
- Otherwise: build argv → `run_action(..., timeout=DEFAULT_ACTION_TIMEOUT)` → `board.refresh()` →
  `board.detail(task)` → build the outcome. `confirmed` is
  `detail.get("human_acceptance", {}).get("note") == note.strip()`.
  `summary` is one of:
  - `accept exited 0 · <ID> accepted at <at>`
  - `accept exited 0 · the kit did not record this note; see the output below`
  - `accept exited <n> · the kit refused; see the output below`
  - `accept did not run · <reason>`
- Still no other command in the module. No PySide6 import.

### `src/projectboard/dialogs.py` (extend)

`AcceptDialog(QDialog)` with attributes `body` (QLabel), `note_label`, `note_field`
(`QPlainTextEdit`), `evidence_label`, `evidence_field` (`QLineEdit`), `confirm`, `cancel`.

- Title: `Record V4 acceptance for <ID>?`
- Body:
  ```
  Project: <project>
  Task:    <ID> - <title>
  Status:  <status>

  V4 is your manual acceptance: what you actually ran and what you saw.
  The board passes your note to aiw accept; the kit records it in the task's LOG.md,
  TASK.yaml and EVIDENCE.md.

  This does not close the task. Closing is a separate, deliberate step.
  ```
- `note_label`: `What did you run, and what did you see? (at least 8 characters)`
- `note_field` is empty on open, with placeholder text
  `ran the board, clicked through five tasks, detail pane filled every time` — a placeholder is grey
  and never counts as content.
- `evidence_label`: `Evidence path (optional - a screenshot, log or steps you used)`
- Buttons: `Record acceptance` / `Cancel`. `Cancel` is the default; `Record acceptance` is disabled
  while `len(note_field.toPlainText().strip()) < 8`; Esc rejects. No prefill, no autofill, no
  remembered note from a previous task.

### `src/projectboard/app.py`

- `accept_button` ("Accept…") joins the action bar, after Verify.
- Enabled only when: a task is selected, its detail has been loaded, `status` is `verifying` or
  `in_review`, `detail["gates"]["v4"] == "human"`, and `detail["human_acceptance"]` is empty.
  Otherwise disabled. Tooltip when already accepted: `accepted <at>` (the kit's value); otherwise
  `the kit says: <next_action>`.
- Click → `AcceptDialog` → on accept, the same single-flight job mechanism as FOUNDATION-06 runs
  `actions.accept_task(board, task, note, evidence)` off the GUI thread; the same running/disabled
  state, the same report (`action_status` = `summary`, `action_output` = command + last 25 lines).
- `closeEvent` while running refuses with the same wording pattern, naming `accept`.
- Disabled while any other action runs; starting accept disables Verify and Close.

## Acceptance criteria

1. `accept_argv` produces exactly the documented argv for a note, and appends `--evidence <path>`
   only when the path is non-empty; the note stays a single argument even with spaces and quotes.
2. `accept_task` with a 3-character note does not call `run_action` at all (fake runner spy) and
   returns the `accept not sent` summary.
3. `AcceptDialog` is empty on open; `Record acceptance` is disabled for 0–7 characters (after
   stripping) and enabled at 8; `Cancel` is the default button; Esc rejects.
4. The dialog shows the id, the project, `does not close the task` and the note label above.
5. `accept_button` is disabled before the detail is loaded, for a status outside
   `{verifying, in_review}`, when `gates.v4 != "human"`, and when `human_acceptance` is present
   (tooltip then contains `accepted`); it is enabled for a `in_review` task with a human V4 gate and
   no acceptance.
6. Confirming a dialog with a real note starts exactly one job and calls `accept_task` with that
   exact note; while it runs, all action buttons and Refresh are disabled; after it finishes the
   board re-renders, `action_status` equals the outcome summary, and `accept_button` is now disabled
   because the re-read shows `human_acceptance`.
7. A refusal (exit 1) is reported as `exited 1 · the kit refused` plus the stderr tail; the task's
   displayed status is unchanged; the board does not retry and does not close.
8. A zero exit whose re-read shows no matching note is reported as
   `did not record this note` — never as accepted.
9. Verify from FOUNDATION-06 still works unchanged (its tests stay green), and the board still
   contains no Close behaviour.
10. V0, V1 and V2 green with a run log in `.agentic/runs/`.

## Out of scope

- Close (FOUNDATION-08). No `close` argv, no `--yes`, no typed-ID field here.
- Remembering, suggesting, generating or auto-filling a note; any "acceptance template".
- Passing `--evidence` as a file the board reads or validates — the board passes the string through.
- Editing `TASK.yaml`, `EVIDENCE.md` or `LOG.md`; `aiw` does all writing.
- Any change to `model.py`, `dialogs.py`'s Verify dialog, or the read model.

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
  <!-- Typing a note and seeing the kit record it is a human act; V4 cannot be automated. -->
- Manual (V4):
  1. Pick a real task in `in_review` with a green run, a passing verifier verdict and a human V4
     gate (FOUNDATION-05 after its build is the intended guinea pig).
  2. Select it. `Accept…` is enabled, `Close task…` is not present yet.
  3. Click `Accept…`: the note field is empty and `Record acceptance` is disabled. Type `short` —
     still disabled. Add real words about what you ran — enabled.
  4. Type the note yourself (do not copy a canned sentence), confirm. The report line shows the
     acceptance time; the detail pane shows `human_acceptance`; `.agentic/tasks/<ID>/LOG.md` has a
     `human` row with your note; `TASK.yaml` has `human_acceptance.note` equal to what you typed;
     the task status is still `in_review`.
  5. Re-select the task: `Accept…` is disabled and its tooltip shows when it was accepted.
  6. Try accepting a task without a green run or without a passing verdict: the kit refuses, the
     report shows `exited 1` and the reason, and nothing changes.
  7. Hash the non-task files under `.agentic/`: unchanged except the task's own files.

## Risks / unknowns

- The main risk is a fabricated acceptance note. Mitigations: no prefill, no stored note, a
  placeholder that cannot be submitted, a minimum length, and the kit's own refusal. The board
  cannot prove the human ran the steps; that is inherent to V4 and is why the note is free text.
- `aiw accept` requires `verifying`/`in_review`; a task that moves between the dialog opening and the
  confirm will be refused by the kit. That refusal is reported, not worked around.
- The enablement rule depends on the async detail. Until it loads, Accept is disabled; do not fall
  back to enabling it on status alone.

## Open questions

- None.
