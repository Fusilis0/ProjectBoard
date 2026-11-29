# CONTEXT: COCKPIT-01 - Record the cockpit chat-client boundary and design

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: COCKPIT-01
kind: task
title: Record the cockpit chat-client boundary and design
domain: cockpit
status: in_review
type: contract
stack: desktop-python
schema_version: 2
files:
  - DECISIONS.md
  - docs/design/cockpit.md
  - docs/domains/cockpit.md
  - PROJECT_RULES.md
  - AGENTS.md
  - ROADMAP.md
candidates: []
contract_files: []
architecture_change: false
cross_domain: false
api_change: false
confidence: 0.65
related_task: null
attempt_count: 0
verify_cycles: 1
tier: T1
model: null
escalation_history: []
created: "2026-11-29T21:01:40"
updated: "2026-11-29T21:42:59"
quota_cost: 0
spec_hash: e553ea37298c704e
artifact: docs
artifact_files:
  DECISIONS.md: docs
  docs/design/cockpit.md: docs
  docs/domains/cockpit.md: docs
  PROJECT_RULES.md: docs
  AGENTS.md: docs
  ROADMAP.md: docs
artifact_source: "files:"
gates:
  spec_approval: human
  post_build: auto
  v4: not_applicable
  close: auto
gate_reason: "artifact=docs: the human decision is the SPEC (approved before the build); post-build conformance is machine + verifier evidence"
gate_origin: approval
gates_frozen_at: "2026-11-29T21:42:24"
spec_hash_at_approval: e553ea37298c704e
approved_at: "2026-11-29T21:42:24"
previous_status: approved
last_run:
  path: .agentic/runs/COCKPIT-01-20261129-214224.log
  result: green
  full: true
  tiers:
    v0: PASS
    v1: PASS
    v2: PASS
  at: "2026-11-29T21:42:59"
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
- **S3.** Anything touching `aiw` (the kit's CLI), another project's files, or any irreversible action (a write, a migration, a deploy) is human-only. Rationale: it cannot be undone and cannot be verified by the agent. The local chat client is not an `aiw` action: it sends prompts and answers forms to the local OpenCode service, and that boundary is C2 in `docs/domains/cockpit.md`.
- **S4.** One task in flight. Rationale: parallel work multiplies context reload cost (WIP = 1).
- **S5.** Out-of-scope intuition goes to `ROADMAP.md`, not into the diff. Rationale: captured ideas survive; drive-by edits do not.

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
  another project's files. The kit and the agent remain the only writers.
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

4 of 14 entries (matched on domain/files, newest if no match)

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

## 2026-10-19 — Project discovery: scan a configured root, keyed on `.agentic/tasks/`

**Status:** accepted

**Alternatives considered:**
- **Scan a configured root** (`<root>/*/.agentic/tasks/`) — nothing to keep in sync by hand; the root is one line to set. Costs an explicit root anyway, and can surface trees the human forgot about.
- **Explicit list of project paths in a config file** — fully predictable, no scanning. A new project stays invisible until someone edits the config, which is the failure mode that makes dashboards untrustworthy.
- **Walk the whole filesystem for `.agentic` directories** — no configuration at all, and unacceptably broad: it would descend into unrelated trees, take an unbounded amount of time, and read directories nobody intended to expose to a tool.

**Rationale:** Scanning keeps the board honest without a hand-maintained list, and an explicit root bounds it. §11.3 suggested discovering on `.agentic/config.yaml`; this decision keys on the `.agentic/tasks/` **directory** instead, because `config.yaml` is declared human-owned by rule 3 of every project's `AGENTS.md` and this project does not open it, not even as an existence probe. A directory check gives the same answer and keeps the fence absolute rather than "almost".

**Consequences:** ProjectBoard needs one piece of configuration — the root — and that is the only path-shaped value in the project, supplied by the user at run time rather than hardcoded in source (Q3). A project with no `.agentic/tasks/` yet is invisible; that is acceptable and identical to "a project with zero tasks". Multiple roots, if they are ever needed, are a list, not a broader walk.

**Generated tasks:** Phase 2's board task (not yet created).

## 4. SPEC

# SPEC: COCKPIT-01 - Record the cockpit chat-client boundary and design

## Goal

Record the human's decision that ProjectBoard stays read-only over `.agentic/` and gains one local
OpenCode chat surface: prompts, session status, forms with option buttons, Worker/Designer and model
choice. The result is the decision entry, the design note, the domain invariants, the rule updates,
and the roadmap.

## Contract

The boundary the rest of the cockpit must honour:

- **Allowed:** read `.agentic/` through `aiw ... --json`; discover the local OpenCode service from
  `OPENCODE_SERVICE_FILE`, `$XDG_STATE_HOME/opencode/service.json`,
  `~/.local/state/opencode/service.json`, or `~/.config/opencode/service.json`; authenticate with
  HTTP Basic (`opencode:<password>`); list/create/resume sessions; send prompts; list/answer forms;
  switch agent/model; interrupt; show status.
- **Forbidden:** write `.agentic/` or any project file; run any mutating `aiw` command; record
  acceptance or call `aiw done --said`; log the service password or prompt text; contact anything
  but the local service.
- **"Looks good":** empty prompt box -> prefill `looks good` and do not send; non-empty -> merge
  `looks good\n\n<text>` and send. The board never records acceptance.
- **Roles:** one session per `(project directory, role)`; `worker` and `designer` are the project's
  own agents; the project config chooses their models.

No source code or test change. The design note explains the transport and the failure modes.

## Acceptance criteria

1. `DECISIONS.md` has a 2026-11-29 entry that supersedes the 2026-10-21 observation-only decision for
   the chat surface, preserves the no-`aiw`-write rule, and lists COCKPIT-01/02/03.
2. `docs/design/cockpit.md` exists and states the question, the options, the boundary, the session
   model, the Chat tab, the looks-good rule, the verified transport, the failure modes, and what is
   out of scope.
3. `docs/domains/cockpit.md` exists with numbered invariants C1-C7 and the module contract.
4. `PROJECT_RULES.md` and `AGENTS.md` state the narrowed read-only rule: no `.agentic/` writes, no
   `aiw` writes, local chat control only, no network beyond localhost.
5. `ROADMAP.md` lists COCKPIT-01/02/03, removes the stale in-flight `FOUNDATION-05` line, and marks
   an `aiw` write surface as still "not doing".
6. `git diff --name-only` for the task is within the files listed above; no Python file changes.

## Out of scope

Implementing the control client or the Chat tab; changing the kit; adding a dependency; model
pricing or budget accounting; a terminal; a full transcript viewer.

## Files expected

- DECISIONS.md
- docs/design/cockpit.md
- docs/domains/cockpit.md
- PROJECT_RULES.md
- AGENTS.md
- ROADMAP.md

## Verification

- Tiers: v0, v1, v2
- Artifact: internal
- Manual (V4): none — this is a written decision; the human reviews it in the chat.

## Risks / unknowns

- The service password is a local secret. The design must keep it out of source, tests, logs and the
  UI; `control.py` reads it at runtime.
- Creating an OpenCode session is a change in the chat service, not in project state. The decision
  says so explicitly so a later reviewer does not read it as a write path.
- `GET /api/experimental/usage/limits` is 404 on this build; budget is unavailable in v1 rather than
  guessed from local files.

## Open questions

- (none)

## 5b. Files this task may touch (scope guard)

- `DECISIONS.md`
- `docs/design/cockpit.md`
- `docs/domains/cockpit.md`
- `PROJECT_RULES.md`
- `AGENTS.md`
- `ROADMAP.md`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`

## 7. Last verification output (tail)

```
(from COCKPIT-01-20261129-214224.log)
# verify COCKPIT-01 @ 2026-11-29T21:42:24
# tiers: v0, v1, v2
# changes: .opencode/opencode.jsonc, AGENTS.md, DECISIONS.md, PROJECT_RULES.md, ROADMAP.md, .agentic/tasks/COCKPIT-01/CONTEXT.md, .agentic/tasks/COCKPIT-01/EVIDENCE.md, .agentic/tasks/COCKPIT-01/LOG.md, .agentic/tasks/COCKPIT-01/SPEC.md, .agentic/tasks/COCKPIT-01/TASK.yaml, .agentic/tasks/COCKPIT-01/transitions.jsonl, .agentic/tasks/COCKPIT-02/CONTEXT.md, .agentic/tasks/COCKPIT-02/EVIDENCE.md, .agentic/tasks/COCKPIT-02/LOG.md, .agentic/tasks/COCKPIT-02/SPEC.md, .agentic/tasks/COCKPIT-02/TASK.yaml, .agentic/tasks/COCKPIT-02/transitions.jsonl, .agentic/tasks/COCKPIT-03/CONTEXT.md, .agentic/tasks/COCKPIT-03/EVIDENCE.md, .agentic/tasks/COCKPIT-03/LOG.md, .agentic/tasks/COCKPIT-03/SPEC.md, .agentic/tasks/COCKPIT-03/TASK.yaml, .agentic/tasks/COCKPIT-03/transitions.jsonl, docs/design/cockpit.md, docs/domains/cockpit.md


===== v0 (format / lint) exit=0 =====
$ python -m ruff check . && python -m ruff format --check .
All checks passed!
77 files already formatted

===== v1 (build / typecheck) exit=0 =====
$ python -m mypy src
Success: no issues found in 4 source files

===== v2 (unit tests) exit=0 =====
$ python -m pytest -q
....................................                                     [100%]
36 passed in 14.97s
```
