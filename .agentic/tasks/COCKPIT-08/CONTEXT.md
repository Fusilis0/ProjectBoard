# CONTEXT: COCKPIT-08 - Models dialog: choose the model for each role with prices, save to the project config, and say when the service needs a reload

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: COCKPIT-08
kind: task
title: "Models dialog: choose the model for each role with prices, save to the project config, and say when the service needs a reload"
domain: cockpit
status: in_review
type: normal
stack: desktop-python
schema_version: 2
files:
  - src/projectboard/models_dialog.py
  - src/projectboard/app.py
  - tests/test_models_dialog.py
  - tests/test_app_smoke.py
  - README.md
candidates: []
contract_files: []
architecture_change: false
cross_domain: false
api_change: false
confidence: 0.65
related_task: null
attempt_count: 0
verify_cycles: 3
tier: T1
model: null
escalation_history: []
created: "2026-11-30T14:03:18"
updated: "2026-11-30T14:14:00"
quota_cost: 0
spec_hash: 5bec3d8c061b5051
artifact: user_visible
artifact_files:
  src/projectboard/models_dialog.py: infra
  src/projectboard/app.py: infra
  tests/test_models_dialog.py: test
  tests/test_app_smoke.py: test
  README.md: docs
artifact_source: "files:"
gates:
  spec_approval: human
  post_build: human
  v4: human
  close: human
gate_reason: "artifact=user_visible: only a human can see the rendered result (raised by SPEC: Artifact: user-visible)"
gate_origin: approval
gates_frozen_at: "2026-11-30T14:07:47"
spec_hash_at_approval: a0a7a45832becc32
approved_at: "2026-11-30T14:07:47"
previous_status: in_review
last_run:
  path: .agentic/runs/COCKPIT-08-20261130-141230.log
  result: green
  full: true
  tiers:
    v0: PASS
    v1: PASS
    v2: PASS
  at: "2026-11-30T14:12:34"
verifier_verdict:
  verdict: fail
  blockers: 1
  major: 0
  minor: 0
  criteria_met: 10
  criteria_total: 10
  run: .agentic/runs/COCKPIT-08-20261130-141230.log
  at: "2026-11-30T14:14:00"
  note: "cycle 2 review: one blocker, a SPEC-wording conflict. The SPEC says the model combo shows Name (id) with the price in the price column; the brief asks the list to show prices, and the code shows the price in each combo entry as well as in the column. Decision needed: keep prices in the list (matches the brief) with the SPEC updated, or names only."
```

## 1. Project rules

# PROJECT_RULES.md — ProjectBoard

Invariants for this project. `aiw ctx` includes this file in every `CONTEXT.md`. Rules are cited by
ID (e.g. `A1`) in SPECs, reviews and escalations. Breaking a rule requires a `DECISIONS.md` entry.

ProjectBoard is a local desktop board over the `.agentic/` state of this and sibling projects,
written in Python (ruff / mypy / pytest). It is read-only over project state and adds one local
OpenCode chat surface for prompts, session status, agent questions and Worker/Designer choice. It
must never write project state, run an `aiw` write command, or turn a human gate into a click.

---

## Scope

- **S1.** Work only on `src/**`, `tests/**`, and the docs named in the task's `files:`. Rationale: the task's file list is the reviewer's scope; docs in it are part of the deliverable.
- **S2.** Do not add features that no SPEC asked for. Rationale: unrequested work has no acceptance criteria, so it cannot be verified.
- **S3.** Anything touching `aiw` (the kit's CLI), another project's files, or any irreversible action (a write, a migration, a deploy) is human-only. Rationale: it cannot be undone and cannot be verified by the agent. The local chat client is not an `aiw` action: it sends prompts and answers forms to the local OpenCode service, and that boundary is C2 in `docs/domains/cockpit.md`. The one config write the board may make is the exception in S6.
- **S4.** One task in flight. Rationale: parallel work multiplies context reload cost (WIP = 1).
- **S5.** Out-of-scope intuition goes to `ROADMAP.md`, not into the diff. Rationale: captured ideas survive; drive-by edits do not.
- **S6.** The board may write one file outside its own source: the project's `.opencode/opencode.jsonc`, and only the `model` string of the six agents (`worker`, `designer`, `verifier`, `technical-designer`, `scout`, `scribe`). It writes only through the Models dialog, on an explicit click, after validating the file before and after the write. It never writes `.agentic/` and never runs an `aiw` write. Rationale: the human chooses what each tier costs, and that config is the only place those models are set (DECISIONS 2026-11-30).

## Architecture rules

- **A1.** `CONTRACT_FILES` — the kit's `--json` output schema (owned in the kit, not here) and the board's read-model types once they exist — are contracts. Changing one requires `type: contract` and a decision entry. Rationale: every caller is affected, so the change is design, not implementation.
- **A2.** Dependencies point inward: `view → read model → kit --json`, and `view → cockpit → control → local OpenCode API`. View code renders a read model and never reads workflow files itself. `control` is Qt-free and never touches `.agentic/`. Rationale: reversing the arrows couples the editable layer to the generated/unstable one.
- **A3.** No business logic in `views or widgets`: parsing, ordering and "what is next" belong to the read model or the kit. Rationale: it becomes untestable at V2.
- **A4.** New subsystem or cross-domain change → the designer first. Rationale: decomposition is design work the worker cannot do.
- **A5.** Never edit generated, vendored or binary files (`.agentic/runs/**`, `CONTEXT.md`, `HANDOFF.md`, `EVIDENCE.md`, `.venv/**`, `__pycache__/**`, `dist/**`). Rationale: the pipeline cannot attribute the failure and the next build overwrites it.
- **A6.** State lives in `.agentic/`. Rationale: any model on any day must resume from files.
- **A7.** The human speaks prose; the agent runs the commands. No reply may ask the human to open a terminal, run `aiw`, or type a slash command. Rationale: the human's attention belongs on the result, not the harness.

## Code quality

- **Q1.** Follow the existing style in `pyproject.toml` (ruff, line length 100) and keep `mypy src` clean. Rationale: local consistency beats personal preference.
- **Q2.** No dead code, no commented-out blocks, no `TODO` without a task ID. Rationale: untracked debris is indistinguishable from intent.
- **Q3.** No absolute paths and no environment-specific values in source. Rationale: they break on every machine but the author's.
- **Q4.** Functions stay under `40 lines`; files under `400 lines`. Rationale: reviewability is a hard requirement, not a preference.
- **Q5.** Public behaviour is documented where it is defined. Rationale: docs next to code do not rot.

## Data & secrets

- **D1.** No secret, key, token or password in source, tests, fixtures or logs. Rationale: git history is forever.
- **D2.** Secrets come from runtime sources only: environment variables, or the local OpenCode service file (`~/.local/state/opencode/service.json`, fallback `~/.config/opencode/service.json`). The project root comes from configuration or the command line, never from source. Rationale: rotation must not require a code change.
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

A task is `done` when **all** of the following hold. The worker closes it; the human is not asked to run
anything. For a UI result the human's own words are part of the evidence.

- **DD1.** The pipeline is green for the change, with a run log in `.agentic/runs/`. A trivial fix may use one targeted passing test.
- **DD2.** Non-trivial work was reviewed by the `verifier` subagent in fresh context; findings addressed or explicitly dismissed.
- **DD3.** For a UI change, the worker started the board and the human looked at it and said **looks good / done**; their words are recorded with `aiw done <ID> --said "..."`.
- **DD4.** Diff touches only `files:` in `TASK.yaml`.
- **DD5.** `DECISIONS.md` updated if a contract, dependency or rule changed.
- **DD6.** `.agentic/sessions/worker.md` and `HANDOFF.md` are current where behaviour changed.

## Escalation

- **E1.** Missing info, an external dependency or a broken environment → `blocked`. Rationale: a blocked task is a good outcome; a silent guess is not.
- **E2.** 3 failed build attempts or 3 verify→fix cycles → `needs_design`, stop. Rationale: repeated failure means the SPEC is wrong, not the code.
- **E3.** A SPEC cannot be written → it is not a task; hand it to the designer chat. Rationale: undesigned work has no contract to verify against.
- **E4.** Unverifiable by the agent (visual, device, hardware, real data) → the human looks; the worker records their words. Rationale: the agent must not rubber-stamp what it cannot see.
- **E5.** The fix requires breaking a rule in this file → stop and ask. Rationale: rules change through decisions, never as a side effect.

## 2. Domain: cockpit

# Domain: cockpit

The local chat-control surface of ProjectBoard: one tab that sends prompts to the local OpenCode
service, shows the session state, answers the agent's questions, and lets the human choose Worker or
Designer. It is not a workflow operator.

## Invariants

- **C1 — Read-only over project state.** The cockpit never writes `.agentic/`, a task, a run log, or
  another project's files. The kit and the agent remain the only writers. One exception: the Models
  dialog may write the six agents' `model` strings in the project's `.opencode/opencode.jsonc`, on an
  explicit click, validated before and after (PROJECT_RULES S6, DECISIONS 2026-11-30).
- **C2 — No `aiw` write commands.** The cockpit never runs `aiw verify`, `done`, `verdict`, `accept`,
  `close`, `advance`, `status`, or `sync`. It may read the board through the existing
  `aiw ... --json` read model.
- **C3 — Local only.** The only network destination is the local OpenCode service discovered from
  its service file. No telemetry, no remote model endpoints from the board itself.
- **C4 — No secret in source or logs.** The service password is read at runtime, used for Basic auth,
  and never written to a file, a test, an error message, or the UI.
- **C5 — "Looks good" is not acceptance.** The button prefills when the box is empty; if the human
  typed text, it merges and sends. The board never calls `aiw done --said`; the worker records the
  human's words.
- **C6 — One session per project + role.** The board finds a session by directory and agent before
  creating one; creation happens only on **Start / resume**.
- **C7 — A failure is a message.** A missing service, a 401, a failed form reply or a failed model
  switch is shown in the Chat tab; the Project and Waiting on me tabs keep working.

## Contract

- `projectboard.control` is Qt-free. It owns service discovery, HTTP Basic auth, session lookup and
  creation, prompts, forms, agent/model switching, interrupt, and the `looks_good` merge.
- `projectboard.cockpit` renders the Chat tab and calls `control`. It never reads `.agentic/` and
  never builds an `aiw` command.
- `projectboard.app.MainWindow(board, refresh=True, control=None)` adds the Chat tab at the end.
  `control=None` means the tab is disabled with a reason; the board still works.
- The service protocol is the local OpenAPI surface documented in `docs/design/cockpit.md`.

## Dependencies

The cockpit is a client of the local OpenCode service. If that service changes its auth or form
shape, `control.py` is the one place to update. The board's runtime dependency list does not grow;
`urllib` is stdlib.

## Tests

- `tests/test_control.py` uses a fake transport: no sockets, no real session, no secret.
- `tests/test_cockpit.py` uses a fake control: no network, no real session, no wall-clock dependency.
- The visible result needs the human's look (V4); the tests prove the behaviour, not the taste.

## 3. Decisions that constrain this task

2 of 17 entries (matched on domain/files, newest if no match)

## 2026-11-30 — The board may write the project's OpenCode model config, and nothing else

**Status:** accepted — narrows, in one place, the 2026-11-29 boundary. "Never writes `.agentic/`", "never runs an `aiw` write" and "never records acceptance" still hold.

**Alternatives considered:**
- **Keep the board read-only; the human edits `.opencode/opencode.jsonc` by hand** — no new write path. Rejected: the human does not edit config in a terminal or an editor, and the model choice is exactly what they asked to change in the app.
- **Let the board edit any OpenCode config (permissions, agents, providers)** — one mechanism for everything. Rejected: the permissions are the safety boundary (`external_directory: deny`, the destructive shell list); a model picker must not be able to loosen them.
- **Write only the agents' `model` strings in `.opencode/opencode.jsonc`, validated before and after, on an explicit click in a Models dialog** — chosen.

**Decision:** The Models dialog may write `.opencode/opencode.jsonc` in the selected project, and only the `model` string of the six agents (`worker`, `designer`, `verifier`, `technical-designer`, `scout`, `scribe`). The file is parsed before the write, and the result is parsed again before it replaces the original; a failure leaves the original untouched. The write happens only after an explicit click. The board does not reload the OpenCode service on its own: if the running service still reports the old model, the dialog says so and offers the reload as a separate click. The board never writes `.agentic/`, never runs `aiw`, and never records acceptance.

**Rationale:** Choosing what each tier costs is the human's call, and the project config is the only place those models are set. A one-field, validated, human-clicked write is narrower than the permissions the chat already has, and it leaves the permission boundary where it was.

**Consequences:** `PROJECT_RULES.md` S3 and S6, `AGENTS.md` rule 1, `docs/domains/cockpit.md` C1 and `docs/design/cockpit.md` say the same thing. A config write can change which models run autonomously, so the dialog shows the current and the new value before anything is written. The write path lives in a Qt-free module and is tested on a temporary file only.

**Generated tasks:** CONFIG-02 (the rules and the map), COCKPIT-08 (the Models dialog).

---

## 2026-11-29 — The board is a chat client, not a workflow operator

**Status:** accepted — supersedes in part "2026-10-21 — v5: the board observes; it never runs a workflow action" for the chat surface; the no-`aiw`-write rule is unchanged.

**Alternatives considered:**
- **Keep the board observation-only** — zero new failure modes, but the human still types every prompt in another window and cannot see the chat beside the task. Rejected: it is the problem the human asked to remove.
- **Put the control surface in the terminal/drain wrapper** — no new UI, but the human does not use a terminal; the wrapper is plumbing for a batch run, not a control room. Rejected.
- **Give the board `aiw` Verify / Accept / Close buttons** — the old action layer. It turns human acceptance into a click and makes the board a second workflow authority. Rejected for the reasons in the 2026-10-21 entry.
- **Give the board a local OpenCode chat client** (chosen) — one window for prompts, session state, the agent's questions, and Worker/Designer choice. The board never runs `aiw`, never writes `.agentic/`, and never records acceptance.

**Decision:** ProjectBoard stays read-only over `.agentic/` and gains one local chat surface. It may discover the local OpenCode service, create or resume one session per project+role, send prompts, answer the agent's forms, switch agent/model, and interrupt. It never runs an `aiw` write command, never writes `.agentic/`, and never records acceptance. "Looks good" only prefills when the prompt box is empty; if the human typed text, the board merges it and sends, and the worker records the human's words with `aiw done --said`.

**Rationale:** The human's job is intent, judgement, visual acceptance and the irreversible. The board can remove the context switch without owning the workflow: a chat client can send a prompt and answer a question, but only the agent can verify and only the human's words can close a task. Keeping the board out of `aiw` preserves the evidence chain and every kit precondition. Reading the service token at runtime keeps the local secret out of source, tests and logs.

**Consequences:** The 2026-10-21 "no workflow action" rule is narrowed, not deleted: the board still has no verify/accept/close/approve/block control and still never calls `aiw`. The new surface is a client of OpenCode, whose sessions are chat state, not project state. `control.py` is Qt-free and testable; `cockpit.py` renders the Chat tab. One session per project+role is discovered by location and agent before creation; the project's OpenCode config supplies the Worker/Designer models. The service password is read from its service file at runtime and never appears in source, tests, logs or the UI. `GET /api/experimental/usage/limits` is 404 on v2.0.32, so budget is shown as unavailable in v1. The old `FOUNDATION-06/07/08` action layer stays abandoned.

**Generated tasks:** `COCKPIT-01` (decision and design), `COCKPIT-02` (control client), `COCKPIT-03` (Chat tab).

---

## 4. SPEC

# SPEC: COCKPIT-08 - Models dialog: choose the model for each agent with prices, save to the project config, and say when the service needs a reload

## Goal

The human chooses what each agent costs from the app: a Models button opens a dialog that lists the
enabled models with their base prices per 1M tokens, shows the current choice of the six agents
(`worker`, `designer`, `verifier`, `technical-designer`, `scout`, `scribe`), and saves the changes to the
selected project's `.opencode/opencode.jsonc` through `projectboard.modelconfig`. The write rule is
DECISIONS 2026-11-30 and PROJECT_RULES S6. Saving never reloads the service: the dialog compares what it
saved with what the running service reports, and says so when they differ.

Note: this depends on `CONFIG-03` (the safe writer), which is parked at `needs_design` for a designer
re-open. This task uses the writer as it is in the tree.

## Contract

- `projectboard.models_dialog.ModelsDialog(QDialog)` (new):
  - Constructed with the project name, the project root, the `Control` (or `None`), and
    `synchronous` (for tests). The config is `modelconfig.config_path(root)`.
  - A grid with one row per role: the role name, a model combo, a variant combo and a price label.
    The model combo lists the enabled catalog models (from `control.models`) as
    `Name (id) - price`; the separate price label repeats the price. A price is `free` for a zero
    price, else `$<input> in / $<output> out per 1M` (two decimals). The price stays in the list
    because the human asked to compare free and paid at a glance.
  - The current value of each role comes from the file (`modelconfig.agent_models`). A current model
    missing from the catalog stays in its combo, marked `(not in catalog)`.
  - **Save** is enabled only when a choice differs from the file, the catalog is loaded, and the config
    file exists. It calls `modelconfig.save_models(config, changes)` with `changes` = the differing
    roles' references (`provider/model` plus `#variant` when set). A refusal shows its message in red
    and changes nothing.
  - After a successful save: the dialog reads what the service reports with `control.agent_refs`.
    If every saved role matches, it says the running service reports the saved models. If any role
    differs, it says "Saved. The running OpenCode service still reports the old model for: <roles>.
    Reload its configuration to apply; this cancels pending questions." and shows **Reload service
    config**. The reload button calls `control.reload()` and checks again.
  - With the service off (`control` is `None`) or the catalog unreadable, the dialog says so and Save is
    disabled. With no `.opencode/opencode.jsonc`, it says so and Save is disabled. With an unreadable
    config, it shows the reason and Save is disabled.
  - The dialog never writes anything except through `save_models`, never touches `.agentic/`, never runs
    `aiw`, and never records acceptance.
  - Network calls (`models`, `agent_refs`, `reload`) run on a worker through `QThreadPool`, like the
    Chat tab, and a late result for a closed dialog is dropped.
- `projectboard.app.MainWindow` gets a **Models...** button in the top row next to Refresh. It opens the
  dialog for the selected project. With no project selected it says "Select a project first." in the
  status label. The dialog gets the window's `control` (or `None`).
- `README.md` describes the Models dialog: what it changes, that it writes only the project config, that
  saving does not reload the service, and when the reload is needed.

## Acceptance criteria

1. The dialog lists the enabled models with `free` or the two-decimal per-1M price, from a fake control
   in the test.
2. The six roles show their current values from the file; the designer's `#high` variant is selected
   in its variant combo.
3. Choosing a different model enables Save; Save writes exactly that role's reference to the file
   (checked on a synthetic file in `tmp_path`), and the other roles are unchanged.
4. After a save, a service that still reports the old model shows the reload button and the names of
   the differing roles; clicking it calls `reload()` and the dialog then says the service reports the
   saved models when the fake service now matches.
5. With the service off, the dialog says so and Save is disabled; with no `.opencode/opencode.jsonc`,
   it says so and Save is disabled; with an unreadable config, it shows the reason and Save is disabled.
6. A save that `save_models` refuses (a config made invalid after the dialog opened) shows the refusal
   and leaves the file as it was.
7. The Models button exists; with no project it sets the "Select a project first." message; with a
   project it opens the dialog for that project (checked without a real service).
8. Tests use a fake control, synthetic files in `tmp_path`, offscreen Qt and synchronous jobs: no
   network, no real service, no real project file, no secret, no wall-clock.
9. `README.md` documents the dialog as specified above.
10. `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .` and
    `python -m mypy src` are green.
11. Human V4: open the board, select a project that has `.opencode/opencode.jsonc`, press **Models...**,
    check the models and prices, change one role, press **Save**, and read the message. The human says
    **looks good** if it is clear and matches the file.

## Out of scope

Editing anything but the six agents' model strings; creating a config; the permissions block; a model
for a role that is not one of the six; reloading automatically; writing `.agentic/`; running `aiw`; any
acceptance.

## Files expected

- src/projectboard/models_dialog.py
- src/projectboard/app.py
- tests/test_models_dialog.py
- tests/test_app_smoke.py
- README.md

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
- Manual (V4): start `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects`, select
  ProjectBoard, press **Models...**, look at the list and prices, and press **Save** after one change.
  Say **looks good** if the list, the prices and the message are right.

## Risks / unknowns

- The dialog's network calls must not block the window; they run on the worker pool like the Chat tab.
- A config change does not reach the running service until it reloads; the dialog must say so, not
  pretend the change is live.
- `app.py` is already long (Q4); this adds one button and one handler and no other structure.

## Open questions

- (none)

## 5b. Files this task may touch (scope guard)

- `src/projectboard/models_dialog.py`
- `src/projectboard/app.py`
- `tests/test_models_dialog.py`
- `tests/test_app_smoke.py`
- `README.md`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`

## 7. Last verification output (tail)

```
(from COCKPIT-08-20261130-141230.log)
# verify COCKPIT-08 @ 2026-11-30T14:12:30
# tiers: v0, v1, v2
# changes: .agentic/quota.log, .opencode/opencode.jsonc, AGENTS.md, DECISIONS.md, PROJECT_RULES.md, README.md, docs/design/cockpit.md, docs/domains/cockpit.md, src/projectboard/app.py, src/projectboard/cockpit.py, src/projectboard/control.py, tests/test_app_smoke.py, tests/test_cockpit.py, tests/test_control.py, .agentic/runs/COCKPIT-04-20261130-125524.log, .agentic/runs/COCKPIT-04-20261130-130959.log, .agentic/runs/COCKPIT-04-20261130-131958.log, .agentic/runs/COCKPIT-06-20261130-132955.log, .agentic/runs/COCKPIT-07-20261130-133836.log, .agentic/runs/COCKPIT-07-20261130-134956.log, .agentic/runs/COCKPIT-08-20261130-141029.log, .agentic/runs/COCKPIT-08-20261130-141212.log, .agentic/runs/CONFIG-01-20261130-111238.log, .agentic/runs/CONFIG-02-20261130-135743.log, .agentic/runs/CONFIG-03-20261130-140458.log, .agentic/runs/CONFIG-03-20261130-140515.log, .agentic/runs/CONFIG-03-20261130-140645.log, .agentic/tasks/COCKPIT-04/CONTEXT.md, .agentic/tasks/COCKPIT-04/EVIDENCE.md, .agentic/tasks/COCKPIT-04/LOG.md, .agentic/tasks/COCKPIT-04/SPEC.md, .agentic/tasks/COCKPIT-04/TASK.yaml, .agentic/tasks/COCKPIT-04/transitions.jsonl, .agentic/tasks/COCKPIT-05/CONTEXT.md, .agentic/tasks/COCKPIT-05/EVIDENCE.md, .agentic/tasks/COCKPIT-05/LOG.md, .agentic/tasks/COCKPIT-05/SPEC.md, .agentic/tasks/COCKPIT-05/TASK.yaml, .agentic/tasks/COCKPIT-05/transitions.jsonl, .agentic/tasks/COCKPIT-06/CONTEXT.md, .agentic/tasks/COCKPIT-06/EVIDENCE.md, .agentic/tasks/COCKPIT-06/LOG.md, .agentic/tasks/COCKPIT-06/SPEC.md, .agentic/tasks/COCKPIT-06/TASK.yaml, .agentic/tasks/COCKPIT-06/transitions.jsonl, .agentic/tasks/COCKPIT-07/CONTEXT.md, .agentic/tasks/COCKPIT-07/EVIDENCE.md, .agentic/tasks/COCKPIT-07/LOG.md, .agentic/tasks/COCKPIT-07/SPEC.md, .agentic/tasks/COCKPIT-07/TASK.yaml, .agentic/tasks/COCKPIT-07/transitions.jsonl, .agentic/tasks/COCKPIT-08/CONTEXT.md, .agentic/tasks/COCKPIT-08/EVIDENCE.md, .agentic/tasks/COCKPIT-08/LOG.md, .agentic/tasks/COCKPIT-08/SPEC.md, .agentic/tasks/COCKPIT-08/TASK.yaml, .agentic/tasks/COCKPIT-08/transitions.jsonl, .agentic/tasks/CONFIG-01/CONTEXT.md, .agentic/tasks/CONFIG-01/EVIDENCE.md, .agentic/tasks/CONFIG-01/LOG.md, .agentic/tasks/CONFIG-01/SPEC.md, .agentic/tasks/CONFIG-01/TASK.yaml, .agentic/tasks/CONFIG-01/transitions.jsonl, .agentic/tasks/CONFIG-02/CONTEXT.md, .agentic/tasks/CONFIG-02/EVIDENCE.md, .agentic/tasks/CONFIG-02/LOG.md, .agentic/tasks/CONFIG-02/SPEC.md, .agentic/tasks/CONFIG-02/TASK.yaml, .agentic/tasks/CONFIG-02/transitions.jsonl, .agentic/tasks/CONFIG-03/CONTEXT.md, .agentic/tasks/CONFIG-03/EVIDENCE.md, .agentic/tasks/CONFIG-03/LOG.md, .agentic/tasks/CONFIG-03/SPEC.md, .agentic/tasks/CONFIG-03/TASK.yaml, .agentic/tasks/CONFIG-03/transitions.jsonl, src/projectboard/modelconfig.py, src/projectboard/models_dialog.py, src/projectboard/transcript.py, src/projectboard/transcript_pane.py, tests/test_modelconfig.py, tests/test_models_dialog.py, tests/test_transcript.py, tests/test_transcript_pane.py


===== v0 (format / lint) exit=0 =====
$ python -m ruff check . && python -m ruff format --check .
All checks passed!
121 files already formatted

===== v1 (build / typecheck) exit=0 =====
$ python -m mypy src
Success: no issues found in 10 source files

===== v2 (unit tests) exit=0 =====
$ python -m pytest -q
........................................................................ [ 50%]
.......................................................................  [100%]
143 passed in 2.66s
```
