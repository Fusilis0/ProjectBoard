# CONTEXT: COCKPIT-04 - Fix: the Chat tab loads the model list for the selected role when a session is found or the role changes

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: COCKPIT-04
kind: fix
title: "Fix: the Chat tab loads the model list for the selected role when a session is found or the role changes"
domain: cockpit
status: approved
type: normal
stack: desktop-python
schema_version: 2
files:
  - src/projectboard/cockpit.py
  - tests/test_cockpit.py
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
created: "2026-11-30T12:53:31"
updated: "2026-11-30T12:54:03"
quota_cost: 0
spec_hash: b884614ce8787109
artifact: user_visible
artifact_files:
  src/projectboard/cockpit.py: infra
  tests/test_cockpit.py: test
artifact_source: "files:"
gates:
  spec_approval: human
  post_build: human
  v4: human
  close: human
gate_reason: "artifact=user_visible: only a human can see the rendered result (raised by SPEC: Artifact: user-visible)"
gate_origin: approval
gates_frozen_at: "2026-11-30T12:54:03"
spec_hash_at_approval: b884614ce8787109
approved_at: "2026-11-30T12:54:03"
previous_status: draft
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

# SPEC: COCKPIT-04 - Load the model list for the selected role

## Goal

With role = Designer the Chat tab's model box offers only "Agent default". The model catalog (the
role agents and the enabled models) is loaded only by **Start / resume**, so a chat that is found by
polling, or a role switch, never gets the list for its role. Load the catalog whenever a session is
found or the role changes, so the Designer role can switch models the same way Worker can.

Diagnosis, reproduced on 2026-11-30 against the running service (read-only): switching the role to
Designer finds the existing designer session and enables the box, but the box holds only "Agent
default". The "disabled" state the human saw is the no-session case (no designer chat discovered yet);
it stays disabled and says so.

## Contract

- `projectboard.cockpit.CockpitPanel` loads the catalog (`control.agents(directory)` and
  `control.models(directory)`) on a worker, through the same job pattern as **Start / resume**. The
  catalog is loaded once per project directory, on the first poll that finds a session; a role switch
  repopulates the box from the loaded catalog without another call.
- The model box lists for the **selected role**: "Agent default", then the role's agent model
  (marked "(agent)"), then the enabled models. A poll never repopulates the box, so a selection the
  human made is not reset every 2 s.
- The model box is enabled when a chat session for the selected role exists, and disabled while none
  exists (the state line already says "No designer chat yet - Start / resume").
- If the catalog call fails, the box keeps "Agent default", the message says
  "model list unavailable: <reason>", and the next **Start / resume** retries. No retry loop on poll.
- Choosing a model calls `set_model` on that role's session; "Agent default" calls `set_agent`.
- No change to `control.py`, `app.py`, `model.py` or the kit.

## Acceptance criteria

1. A designer session found by polling (no Start / resume click) gives the designer role its agent
   entry and the enabled models, and the box is enabled.
2. Switching the role from Worker to Designer repopulates the box with the designer entries; switching
   back restores the worker entries.
3. With role = Designer, choosing an enabled model calls `set_model` on the designer session. This is
   the regression test for the reported bug.
4. A role with no session keeps the model box disabled.
5. A poll does not reset the box: a selection made by the human survives the next poll.
6. A failing catalog call shows "model list unavailable" in the Chat tab and does not crash.
7. Tests use the fake control only: no network, no real service, no wall-clock.
8. `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .` and
   `python -m mypy src` are green.
9. Human V4: open the Chat tab, choose Designer, open the Model box, see the designer and enabled
   models, and choose one. The human says **looks good**.

## Out of scope

The transcript pane; the Models dialog; any config write; changing session discovery; changing
`control.py`; changing the kit.

## Files expected

- src/projectboard/cockpit.py
- tests/test_cockpit.py

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
- Manual (V4): start `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects`, open the
  Chat tab, switch the role to Designer, and open the Model box. Say **looks good** if the designer
  entries and the enabled models are listed and a model can be chosen.

## Risks / unknowns

- The catalog is a second service call on discovery; it runs off the GUI thread like every other call.
- A catalog result that arrives after the project changed must not fill the wrong project's list.

## Open questions

- (none)

## 5b. Files this task may touch (scope guard)

- `src/projectboard/cockpit.py`
- `tests/test_cockpit.py`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`
