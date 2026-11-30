# CONTEXT: COCKPIT-05 - Chat tab: scrollable transcript of the selected session (agent text, tool calls, status)

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: COCKPIT-05
kind: task
title: "Chat tab: scrollable transcript of the selected session (agent text, tool calls, status)"
domain: cockpit
status: draft
type: normal
stack: desktop-python
schema_version: 2
files:
  - src/projectboard/transcript.py
  - src/projectboard/transcript_pane.py
  - src/projectboard/control.py
  - src/projectboard/cockpit.py
  - tests/test_transcript.py
  - tests/test_control.py
  - tests/test_cockpit.py
  - README.md
  - docs/design/cockpit.md
candidates: []
contract_files: []
architecture_change: false
cross_domain: false
api_change: false
confidence: 0.65
related_task: null
attempt_count: 0
verify_cycles: 0
tier: T2
model: null
escalation_history: []
created: "2026-11-30T13:28:39"
updated: "2026-11-30T13:28:39"
quota_cost: 0
spec_hash: 7c74389f72e7ee46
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

1 of 14 entries (matched on domain/files, newest if no match)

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

# SPEC: COCKPIT-05 - Chat tab: scrollable transcript of the selected session (agent text, tool calls, status)

> Fill this in (usually the designer chat), then freeze it with `aiw status COCKPIT-05 approved`.
> Section names are fixed. Acceptance criteria must be numbered and independently checkable.

## Goal
Chat tab: scrollable transcript of the selected session (agent text, tool calls, status)

## Contract
<EDIT: the interfaces this change must honour. "No contract change" is a valid answer.>

## Acceptance criteria
1. <EDIT: one sentence, checkable by looking at evidence>
2. <EDIT: ...>

## Out of scope
- <EDIT: what this task explicitly does NOT do>

## Files expected
- src/projectboard/transcript.py
- src/projectboard/transcript_pane.py
- src/projectboard/control.py
- src/projectboard/cockpit.py
- tests/test_transcript.py
- tests/test_control.py
- tests/test_cockpit.py
- README.md
- docs/design/cockpit.md

## Verification
- Tiers: v0, v1, v2
- Artifact: internal
  <!-- internal | user-visible. `user-visible` FORCES your V4 gate. It can raise the
       gate, never lower it; the file list decides the rest. -->
- Manual (V4): none — or list the exact steps only a human can perform

## Risks / unknowns
- <EDIT>

## Open questions
- (must be empty before status becomes `approved`)

## 5b. Files this task may touch (scope guard)

- `src/projectboard/transcript.py`
- `src/projectboard/transcript_pane.py`
- `src/projectboard/control.py`
- `src/projectboard/cockpit.py`
- `tests/test_transcript.py`
- `tests/test_control.py`
- `tests/test_cockpit.py`
- `README.md`
- `docs/design/cockpit.md`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`
