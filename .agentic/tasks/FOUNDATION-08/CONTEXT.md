# CONTEXT: FOUNDATION-08 - Close: typed task-ID confirmation over the kit's DoD preconditions, executed by aiw close

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: FOUNDATION-08
kind: task
title: "Close: typed task-ID confirmation over the kit's DoD preconditions, executed by aiw close"
domain: foundation
status: draft
type: normal
stack: desktop-python
schema_version: 2
files:
  - src/projectboard/actions.py
  - src/projectboard/app.py
  - tests/test_actions.py
  - tests/test_app_actions.py
candidates: []
contract_files: []
architecture_change: false
cross_domain: false
api_change: false
confidence: 0.65
related_task: null
attempt_count: 0
verify_cycles: 0
tier: T1
model: null
escalation_history: []
created: "2026-10-21T14:41:12"
updated: "2026-10-21T14:41:12"
quota_cost: 0
spec_hash: 7415fbd6b4a7ae07
```

## 1. Project rules

# PROJECT_RULES.md — ProjectBoard

Invariants for this project. `aiw ctx` includes this file in every `CONTEXT.md`. Rules are cited by
ID (e.g. `A1`) in SPECs, reviews and escalations. Breaking a rule requires a `DECISIONS.md` entry.

ProjectBoard is a local, read-only desktop dashboard over the `.agentic/` state of this and sibling
projects, written in Python (ruff / mypy / pytest). It must never write project state, run the
pipeline on the human's behalf, or turn a human gate into a click.

---

## Scope

- **S1.** Work only on what is in `src/**` and `tests/**`. Rationale: the source tree is the only place a reviewer can see.
- **S2.** Do not add features that no SPEC asked for. Rationale: unrequested work has no acceptance criteria, so it cannot be verified.
- **S3.** Anything touching `aiw` (the kit's CLI), another project's files, or any irreversible action (a write, a migration, a deploy) is human-only. Rationale: it cannot be undone and cannot be verified by the agent.
- **S4.** One task in flight. Rationale: parallel work multiplies context reload cost (WIP = 1).
- **S5.** Out-of-scope intuition goes to `ROADMAP.md`, not into the diff. Rationale: captured ideas survive; drive-by edits do not.

## Architecture rules

- **A1.** `CONTRACT_FILES` — the kit's `--json` output schema (owned in the kit, not here) and the board's read-model types once they exist — are contracts. Changing one requires `type: contract` and a decision entry. Rationale: every caller is affected, so the change is design, not implementation.
- **A2.** Dependencies point inward: `view → read model → kit --json`. View code renders a read model and never reads workflow files itself. Rationale: reversing the arrows couples the editable layer to the generated/unstable one.
- **A3.** No business logic in `views or widgets`: parsing, ordering and "what is next" belong to the read model or the kit. Rationale: it becomes untestable at V2.
- **A4.** New subsystem or cross-domain change → Architect first. Rationale: decomposition is design work the Builder cannot do.
- **A5.** Never edit generated, vendored or binary files (`.agentic/runs/**`, `CONTEXT.md`, `HANDOFF.md`, `EVIDENCE.md`, `.venv/**`, `__pycache__/**`, `dist/**`). Rationale: the pipeline cannot attribute the failure and the next build overwrites it.
- **A6.** State lives in `.agentic/`. Rationale: any model on any day must resume from files.

## Code quality

- **Q1.** Follow the existing style in `pyproject.toml` (ruff, line length 100) and keep `mypy src` clean. Rationale: local consistency beats personal preference.
- **Q2.** No dead code, no commented-out blocks, no `TODO` without a task ID. Rationale: untracked debris is indistinguishable from intent.
- **Q3.** No absolute paths and no environment-specific values in source. Rationale: they break on every machine but the author's.
- **Q4.** Functions stay under `40 lines`; files under `400 lines`. Rationale: reviewability is a hard requirement, not a preference.
- **Q5.** Public behaviour is documented where it is defined. Rationale: docs next to code do not rot.

## Data & secrets

- **D1.** No secret, key, token or password in source, tests, fixtures or logs. Rationale: git history is forever.
- **D2.** Secrets, if any ever exist, come from `environment variables injected at runtime`; the project root comes from configuration or the command line, never from source. Rationale: rotation must not require a code change.
- **D3.** `Project data — task titles, log lines, and paths from other projects` is never logged or sent anywhere. Rationale: logs are the least-protected copy of your data.
- **D4.** Schema changes are migrations, and migrations are human-only. Rationale: data loss is irreversible.
- **D5.** Test data is synthetic. Rationale: production data in a dev database is a breach waiting to happen.

## Dependencies

- **P1.** Do not add a dependency without a `DECISIONS.md` entry. Rationale: a dependency is a permanent contract with a stranger.
- **P2.** Prefer the standard library and what is already installed. Rationale: every package is supply-chain surface.
- **P3.** Pin versions; commit the lockfile. Rationale: reproducible builds are the baseline for V1.
- **P4.** No dependency `abandoned for more than 12 months, or under a licence incompatible with a private local tool`. Rationale: an unmaintained or mislicensed dependency is a future forced migration.

## Testing

- **T1.** Test-visible behaviour must be tested. Rationale: a change that adds logic and no test is incomplete.
- **T2.** Tests are deterministic — no network, no wall-clock, no ordering assumptions. Rationale: a flaky V2 trains you to ignore red.
- **T3.** New logic → at least one success case and one failure case. Rationale: the failure path is where bugs live.
- **T4.** Never skip, delete or weaken a failing test to make the pipeline green. Rationale: that converts a real failure into a silent one.
- **T5.** Coverage floor: `no drop on changed lines`; a docs-only task is checked by inspection, not a number. Rationale: a floor catches regressions without demanding a number nobody believes.

## Definition of Done

A task is `done` only when **all** of the following hold. The agent may not set `done`; only a human can.

- **DD1.** V0–V3 green, with a run log in `.agentic/runs/`.
- **DD2.** Verifier pass in a fresh context, findings addressed or explicitly dismissed.
- **DD3.** V4 manual acceptance performed by the human (`the exact steps are written in each task's SPEC; the inherited profile's acceptance list belongs to another project`).
- **DD4.** Diff touches only `files:` in `TASK.yaml`.
- **DD5.** `DECISIONS.md` updated if a contract, dependency or rule changed.
- **DD6.** `HANDOFF.md` written and docs updated by the Scribe where behaviour changed.

## Escalation

- **E1.** Missing info, an external dependency or a broken environment → `blocked`. Rationale: a blocked task is a good outcome; a silent guess is not.
- **E2.** 3 failed build attempts or 3 verify→fix cycles → `needs_design`, stop. Rationale: repeated failure means the SPEC is wrong, not the code.
- **E3.** A SPEC cannot be written → it is not a task; escalate to `/design`. Rationale: undesigned work has no contract to verify against.
- **E4.** Unverifiable by the agent (visual, device, hardware, real data) → human V4. Rationale: the agent must not rubber-stamp what it cannot see.
- **E5.** The fix requires breaking a rule in this file → stop and ask. Rationale: rules change through decisions, never as a side effect.

## 2. Domain: foundation

# foundation

ProjectBoard's foundation domain: reading the agentic workflow state of one or more projects and
showing the human what to do next.

## Invariants

- **Read-only.** The board never writes project state. From Phase 3 the only write path is `aiw`
  invoked with `cwd=<project>`; today there is none.
- **`next_action` is owned by the kit.** It comes from the kit's `--json` (itself derived from
  `_derive_next_action`) and is rendered verbatim. The board never re-derives or rewords it.
- **No direct `TASK.yaml` parsing** once the kit's `--json` exists. The kit owns the schema; the
  board consumes the JSON and renders a read model.
- **`in_review` means waiting on the human**, not an agent: review, V4, then close or advance.
- **Discovery** keys on `<root>/*/.agentic/tasks/` directories. `config.yaml` is never opened, not
  even as an existence probe.
- **`.agentic/**` noise is filtered** from any scope view (run logs, `LOG.md`, `HANDOFF.md`,
  `EVIDENCE.md`), or every task looks like a scope violation.
- **No network, no telemetry, no agent spawning.** The workflow data never leaves the machine.
- **A project with zero tasks is normal**, not an error.

## 3. Decisions that constrain this task

5 of 10 entries (matched on domain/files, newest if no match)

## 2026-10-21 — Stack for the board: PySide6 desktop

**Status:** accepted

**Alternatives considered:**
- **PySide6 desktop** — reuses the existing `desktop-python` profile, gives a real window, a project selector and a native folder picker, and matches the UI SmartPhotoAlbum will eventually need; costs a large runtime dependency and packaging before anyone else runs it.
- **Local stdlib web page** (`http.server` + one HTML file) — least code and JSON is natural, but costs a local server, a browser tab instead of an app, and a folder picker the browser will not give; rejected.
- **`aiw board` terminal subcommand** — lives where the data lives and needs no packaging, but it is not a GUI and the Phase 0 verdict already rejected the terminal form on use; rejected.
- **Decide later** — the Phase 0 verdict exists precisely to end this deferral; deferring again blocks Phase 2 for no new evidence; rejected.

**Decision:** The board is a **PySide6 desktop application**, one window, read-only, launched as `python -m projectboard --root <ROOT>`. PySide6 is pinned to `6.12.0`, the version installed and tested at build time.

**Rationale:** The Phase 0 verdict said the human wants to click, not read a table. PySide6 is the only option that gives a real window and a native picker without inventing a server, and it is the stack this project's profile already assumes; the web page would have been cheaper today and a second thing to maintain tomorrow.

**Consequences:** PySide6 becomes the project's only runtime dependency (P1, P3), so a fresh clone must install it and packaging/installer work is owed before anyone else runs the board. The view stays thin — grouping, ordering and `next_action` live in the read model or the kit (A2, A3) — and the window is tested offscreen, so V2 needs no display. The decision does not add a write path: the board still never calls `aiw status`, `accept` or `close`.

**Generated tasks:** `FOUNDATION-03` (the board this entry was written by).

## 2026-10-20 — Phase 0 verdict (b) "GUI earned"; Phase 2 needs a stack decision and the kit's `--json`

**Status:** accepted

**Alternatives considered:**
- **(a) The terminal table is ~80% of what the human wanted; no GUI** — would have ended the project at Phase 0 for one task's cost; rejected after the human read the real table.
- **(b) The human wanted to click: the GUI is earned** — costs a stack decision, a kit `--json` contract task, and Phase 2's board; accepted.
- **Choose the stack before the spike** — would have picked a rendering stack with no evidence of which columns matter (`BRIEF.md` §6, §10); rejected.

**Decision:** The Phase 0 verdict is **(b) "GUI earned"**, recorded by the human at `2026-10-20T14:09:50` in `.agentic/tasks/FOUNDATION-01/LOG.md` after running the spike over `C:\Users\PC\Documents\ARCA9_Projects`: the table showed the state correctly, but the human wants a visual desktop board — which task is running, which is done, and what is planned — not a terminal table. This supersedes the 2026-10-19 "Stack for the board: deferred to the spike verdict" entry, which stays in the ledger marked `superseded by` this one.

**Rationale:** The spike existed to prevent choosing a rendering stack on a guess (`BRIEF.md` §10). It cost one task and turned "I think I want a GUI" into evidence: the columns the board must surface are known (`status`, `waiting on`, `next action`), and the terminal form was rejected on use, not in theory. Committing to PySide6 or a web page before that answer would have risked paying for the wrong thing twice.

**Consequences:** Phase 2 is gated on two prerequisites, both still open: (1) a new entry naming the GUI stack (PySide6 desktop or a local stdlib web page), which is a dependency decision under P1; and (2) a `type: contract` task adding `--json` to `aiw list`, `aiw show`, `aiw next` and `aiw status` in the kit — a shared, human-owned file this project cannot edit. Until both exist the board has no legitimate data interface. The throwaway spike (`src/projectboard/spike.py`, `tests/test_spike.py`) is deleted by the Phase 2 task that supersedes it, not by this docs cleanup: deleting it now leaves `pytest` with nothing to collect (exit 5) and V2 red. The kit's template text in `AGENTS.md`, `PROJECT_RULES.md`, `ROADMAP.md` and `DECISIONS.md` is cleaned up by `FOUNDATION-02`; from here the files describe this project only.

**Generated tasks:** `FOUNDATION-01` (the spike and its verdict); `FOUNDATION-02` (the cleanup this entry is part of).

## 2026-10-19 — Stack for the board: deferred to the spike verdict

**Status:** superseded by 2026-10-20 — Phase 0 verdict (b) "GUI earned"

**Alternatives considered:**
- **PySide6 desktop** — reuses the existing `desktop-python` profile and gives a real folder picker, but it would be the first Qt code in this world (before SmartPhotoAlbum has a UI), a second PySide6 app to maintain, and a new dependency to install and justify (P1).
- **Local stdlib web page** (`http.server` + one HTML file, no build step) — least code, JSON is natural, open it in a tab. Costs a local server and a native folder picker; decision 9 in SmartPhotoAlbum rejected a local server for different reasons that do not obviously transfer.
- **`aiw board` subcommand in the kit** (`rich` tables) — lives where the data lives, zero packaging. Not a GUI; weakest on "visualised".
- **Decide now, without evidence** — cheapest today, but it means choosing a rendering stack before anyone has seen which columns matter. `BRIEF.md` §6 asks exactly this to be prevented.

**Decision:** Choose no stack yet. `FOUNDATION-01` (the Phase 0 spike) is the input to the choice: it prints the `project | id | status | waiting on | next action` table for real projects, and the human records whether that is ~80% of what they wanted or whether they kept wanting to click. The `DECISIONS.md` entry that names a stack is written when that verdict exists.

**Rationale:** Every option is priced on a guess about what the human actually needs to see, and that is the one thing nobody can guess in advance (`BRIEF.md` §10). The spike costs one task; choosing wrongly costs a project. Notably, the spike's own verdict may make option 3 the answer — in which case a GUI stack was never needed — so committing to PySide6 or a web page now risks paying for the wrong thing twice.

**Consequences:** `stack: desktop-python` stays in `.agentic/config.yaml` as an inherited default, so V0–V2 are the Python toolchain (ruff / mypy / pytest) and not a real statement about the board's UI. No GUI dependency is added, so the profile's P1/dependency surface is unchanged. Phase 2 cannot start until this entry is superseded. The spike itself is terminal-only and stack-agnostic, so this deferral costs it nothing. If the verdict is "I want to click" and the answer is PySide6, that is a new dependency and a new decision before any Phase 2 code exists.

**Generated tasks:** `FOUNDATION-01` (the spike, which produces the verdict).

## 2026-10-19 — `--json` belongs in the kit, not in a ProjectBoard wrapper

**Status:** accepted

**Alternatives considered:**
- **Add `--json` to `aiw list` / `show` / `next` / `status`** — small change in `tools/aiw.py`; the kit keeps owning the schema and the board becomes a dumb renderer. Costs a change to a shared, human-owned file, and turns `TASK.yaml` into a cross-program contract.
- **Parse `TASK.yaml` and `LOG.md` directly from ProjectBoard** — works today with no change to the kit. Hardcodes a schema that lives outside every repo into a UI, so the first kit tweak renames a field and the board silently renders nothing (`BRIEF.md` §5).
- **A wrapper process in this repo that shells out to `aiw` and re-serialises its text output** — no kit change, but it parses human-formatted tables, which is a worse contract than the YAML it was trying to avoid.

**Rationale:** The kit is shared by every project, so it is the natural home for the machine interface; a wrapper would put the schema knowledge in the one place that cannot keep it current. The second-reader consequence is real and is the argument *for* doing it properly: the moment a second program reads `TASK.yaml`, that format stops being an implementation detail and becomes a contract, which under this workflow's own rules (A1, P1) requires a type and a decision. The kit would apply its own rules to itself, which is a good sign.

**Consequences:** A `type: contract` task against the kit, adding `--json` to `aiw list`, `aiw show`, `aiw next` and `aiw status`, including `next_action` derived from `_derive_next_action`. Until it exists and is released, ProjectBoard has no legitimate schema dependency: `FOUNDATION-01` imports the kit's private `load_yaml` and `_derive_next_action` only because it is throwaway, and its LOG verdict must record this. The kit's output format becomes a versioned interface and cannot change casually. The change is human-owned (rule 3 everywhere) and cannot be made by this project's Builder.

**Generated tasks:** none here — the task is written and run against the kit, not against ProjectBoard. Raised by `FOUNDATION-01` and tracked on the roadmap under the kit.

## 2026-10-19 — The `desktop-python` profile stays in the kit; the machine dependency is accepted

**Status:** accepted

**Alternatives considered:**
- **Accept the machine dependency** — the profile resolves because `.agentic/config.yaml` says `stack: desktop-python` and the kit is on this machine. A fresh clone elsewhere fails at `aiw new`.
- **Commit a copy of the profile into `.agentic/profiles/`** — self-contained repo. Forks the profile, so kit updates stop reaching this project and the forked copy freezes SmartPhotoAlbum-specific content in place.

**Rationale:** The kit already implements the fallback (`profiles_dir()` prefers `KIT_ROOT/tools/profiles` and falls back to `.agentic/profiles`), so a per-project copy is a supported escape hatch rather than the normal path — and using it would make two sources of truth for one stack. The real hazard is not portability, it is that this profile's `paths.contract` and `acceptance` list are SmartPhotoAlbum's (synthetic photos, thumbnails, its decision 6). Forking would freeze that into ProjectBoard and hide it; accepting the dependency keeps it visible in one place.

**Consequences:** This project builds on this machine only, and a fresh clone needs the kit present before `aiw new` or `aiw verify` work. The profile's `acceptance` list is not this project's, so any task here writes its V4 steps into its own SPEC instead of relying on the profile — `FOUNDATION-01` does exactly that. The profile's `contract` paths (`src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`) do not exist here and are never touched. `.agentic/config.yaml` remains human-owned and unedited.

**Generated tasks:** none. Revisit if this project is ever built on a second machine.

## 4. SPEC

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

## 5b. Files this task may touch (scope guard)

- `src/projectboard/actions.py`
- `src/projectboard/app.py`
- `tests/test_actions.py`
- `tests/test_app_actions.py`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`
