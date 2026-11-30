# CONTEXT: CONFIG-03 - Models config: read and safely write the six agents' model strings in .opencode/opencode.jsonc; catalog prices and variants

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: CONFIG-03
kind: task
title: "Models config: read and safely write the six agents' model strings in .opencode/opencode.jsonc; catalog prices and variants"
domain: config
status: in_review
type: normal
stack: desktop-python
schema_version: 2
files:
  - src/projectboard/modelconfig.py
  - src/projectboard/control.py
  - tests/test_modelconfig.py
  - tests/test_control.py
  - docs/design/cockpit.md
candidates: []
contract_files: []
architecture_change: true
cross_domain: false
api_change: false
confidence: 0.95
related_task: null
attempt_count: 0
verify_cycles: 2
tier: T1
model: null
escalation_history: []
created: "2026-11-30T14:03:17"
updated: "2026-11-30T14:05:19"
quota_cost: 0
spec_hash: eb72c728ef24b30c
artifact: infra
artifact_files:
  src/projectboard/modelconfig.py: infra
  src/projectboard/control.py: infra
  tests/test_modelconfig.py: test
  tests/test_control.py: test
  docs/design/cockpit.md: docs
artifact_source: "files:"
gates:
  spec_approval: human
  post_build: auto
  v4: not_applicable
  close: auto
gate_reason: "artifact=infra: the human decision is the SPEC (approved before the build); post-build conformance is machine + verifier evidence"
gate_origin: approval
gates_frozen_at: "2026-11-30T14:03:34"
spec_hash_at_approval: eb72c728ef24b30c
approved_at: "2026-11-30T14:03:34"
previous_status: in_review
last_run:
  path: .agentic/runs/CONFIG-03-20261130-140515.log
  result: green
  full: true
  tiers:
    v0: PASS
    v1: PASS
    v2: PASS
  at: "2026-11-30T14:05:19"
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

## 2. Domain: config

(no docs/domains/config.md yet - consider creating it, that is how this context gets cheaper next time)

## 3. Decisions that constrain this task

6 of 16 entries (matched on domain/files, newest if no match)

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

## 2026-11-30 — Cheapest verified model per tier in the project config

**Status:** accepted — supersedes the model choices in CONFIG-01 (`verifier` `beam-free#high`, `technical-designer` `big-pickle`, `worker` `deepseek-v4.1-flash-free`, `designer` `beam-free#high`). CONFIG-01's `external_directory: deny` is kept.

**Alternatives considered:**
- **Keep the free models** (`deepseek-v4.1-flash-free` for the worker, `beam-free#high` for the designer and verifier) — zero cost. Rejected: the human asked for the cheapest model that can still do each tier's work, and the free worker and designer were not that measure.
- **The strongest paid model per tier** (for example `gpt-6.2-sol` or `gpt-6.2-astra`) — best quality. Rejected: 10–40 times the price of the cheap tier for work the verified cheap models do.
- **The map below** — chosen: the cheapest verified model per tier, with the verifier on a different model from the worker.

**Decision:** `.opencode/opencode.jsonc` maps `worker` → `opencode/claude-haiku-5-5`, `designer` → `opencode/claude-haiku-5-5#high`, `verifier` → `opencode/gpt-6-luna`, `technical-designer` → `opencode/muse-ember-1.0`, `scout` → `opencode/mimo-v2.6-flash-free`, `scribe` → `opencode/flint-40b-free`. Prices from `GET /api/model` on 2026-11-30, per 1M tokens (input/output): haiku-5-5 0.10/0.50; gpt-6-luna 0.10/0.50; muse-ember-1.0 0.10/0.50; mimo and flint free.

**Rationale:** Each tier takes the cheapest model the live catalog lists as enabled and that is a general, current model. The verifier is a different model from the worker, so the review does not share the worker's blind spots.

**Consequences:** The worker and the designer are now paid models; the quota policy in the kit assumes free tiers, and that policy is the kit's to change. **Kit-side mapping:** the kit's global agent files, `~/.config/opencode/agents/*.md`, and the kit's `docs/05_Model_and_Quota_Policy.md` are outside this project. `external_directory: deny` blocks the board from reading or writing them, and this project's config overrides them for ProjectBoard. This entry does not edit them; the kit owner mirrors the same map there. A later price or model change is a new entry.

**Generated tasks:** CONFIG-02.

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

## 2026-10-19 — The `desktop-python` profile stays in the kit; the machine dependency is accepted

**Status:** accepted

**Alternatives considered:**
- **Accept the machine dependency** — the profile resolves because `.agentic/config.yaml` says `stack: desktop-python` and the kit is on this machine. A fresh clone elsewhere fails at `aiw new`.
- **Commit a copy of the profile into `.agentic/profiles/`** — self-contained repo. Forks the profile, so kit updates stop reaching this project and the forked copy freezes SmartPhotoAlbum-specific content in place.

**Rationale:** The kit already implements the fallback (`profiles_dir()` prefers `KIT_ROOT/tools/profiles` and falls back to `.agentic/profiles`), so a per-project copy is a supported escape hatch rather than the normal path — and using it would make two sources of truth for one stack. The real hazard is not portability, it is that this profile's `paths.contract` and `acceptance` list are SmartPhotoAlbum's (synthetic photos, thumbnails, its decision 6). Forking would freeze that into ProjectBoard and hide it; accepting the dependency keeps it visible in one place.

**Consequences:** This project builds on this machine only, and a fresh clone needs the kit present before `aiw new` or `aiw verify` work. The profile's `acceptance` list is not this project's, so any task here writes its V4 steps into its own SPEC instead of relying on the profile — `FOUNDATION-01` does exactly that. The profile's `contract` paths (`src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`) do not exist here and are never touched. `.agentic/config.yaml` remains human-owned and unedited.

**Generated tasks:** none. Revisit if this project is ever built on a second machine.

## 4. SPEC

# SPEC: CONFIG-03 - Models config: read and safely write the six agents' model strings in .opencode/opencode.jsonc; catalog prices and variants

## Goal

The Models dialog (COCKPIT-08) needs three things this slice provides: read the six agents' model
strings from the project's `.opencode/opencode.jsonc`; change one agent's model string safely (validated
before and after, comments kept, written atomically, refused if the file changed meanwhile); and read
what the service reports for each agent, the catalog prices and the variants, and reload the service
on an explicit request. The write rule is decided in DECISIONS 2026-11-30 and PROJECT_RULES S6. This
slice writes only through `save_models` and only the `model` strings of the six roles.

## Contract

- `projectboard.modelconfig` (new, Qt-free, no network):
  - `AGENT_ROLES = ("worker", "designer", "verifier", "technical-designer", "scout", "scribe")`.
  - `ConfigError(Exception)`: a readable reason for a refusal.
  - `config_path(project_root: Path) -> Path`: `<root>/.opencode/opencode.jsonc`.
  - `strip_jsonc(text: str) -> str`: removes `//` and `/* */` comments outside strings.
  - `parse_config(text: str) -> dict[str, Any]`: JSON after stripping; raises `ConfigError` when the text
    is not JSON or has no `agents` object.
  - `agent_models(text: str) -> dict[str, str]`: the `model` string of each role present.
  - `apply_models(text: str, changes: Mapping[str, str]) -> str`: replaces the `model` string of each
    changed role (a role must appear exactly once as `"<role>": { "model": "..." }`), keeps every other
    byte, and returns the new text. It validates before (`agent_models` of the input) and after (the
    result must equal the old map with the changes applied); a failure raises `ConfigError`.
  - `save_models(path: Path, changes: Mapping[str, str]) -> str`: reads the file as bytes, applies the
    changes, re-reads the file and refuses with `ConfigError` if it changed in between, then writes the
    new bytes to a temporary file in the same folder and replaces the original with `os.replace`. It
    returns the new text. A missing file raises `ConfigError("this project has no .opencode/opencode.jsonc")`.
    The temporary file is removed on failure.
  - `live_mismatch(saved: Mapping[str, str], live: Mapping[str, str]) -> list[str]`: the roles, in
    `AGENT_ROLES` order, whose saved model differs from the live one (a role missing from `live` counts).
- `projectboard.control.Control` (existing class, additive):
  - `agent_refs(directory: str) -> dict[str, str]`: `GET /api/agent?location[directory]=…`, every row
    (primary and subagent) with its `provider/model[#variant]` reference; rows without a model are left
    out.
  - `reload() -> None`: `POST /api/location/reload` (204). Its side effect is documented in the
    docstring: it rebuilds every loaded location and cancels pending forms.
  - `Model` gains `cost_input: float = 0.0` and `cost_output: float = 0.0` (USD per 1M tokens, the base
    tier, not a context tier), and `variants: tuple[str, ...] = ()` (variant IDs such as `high`). A
    `cost` that is an object or a list is read the same way; a free model has zeros.
- `docs/design/cockpit.md` gets a short "Models" section: the six roles, the one write, the validation,
  the reload as an explicit step, and the service endpoints used (`GET /api/model`, `GET /api/agent`,
  `POST /api/location/reload`).

## Acceptance criteria

1. `strip_jsonc` keeps `//` inside a string (`"https://x"`), removes `//` and `/* */` comments outside
   strings, and leaves a file with only comments and braces valid after stripping.
2. `agent_models` returns the six roles of the project file with their model strings, and omits a role
   that is absent.
3. `apply_models` changes exactly the named role's string, keeps every comment and every other byte,
   and the other five roles come back unchanged. A role that appears zero or twice raises `ConfigError`.
4. `apply_models` refuses a change that would not validate (for example a non-JSON input) and returns
   nothing.
5. `save_models` writes the change to a file in `tmp_path` (never the real project file), leaves no
   temporary file behind, and keeps CRLF or LF line endings as they were.
6. `save_models` refuses, and writes nothing, when the file changed between the read and the write.
7. `save_models` on a missing file raises `ConfigError` with the reason; nothing is created.
8. `live_mismatch` lists exactly the roles whose live model differs, and a role missing from `live`.
9. `Control.agent_refs` returns subagent references too (the verifier, scout and scribe are subagents)
   and skips a row without a model; `Control.reload` sends `POST /api/location/reload` with no body.
10. `Model` cost and variants are read from a cost object and from a cost list (base tier, no `tier`
    key), and a free model has zero prices.
11. `projectboard.modelconfig` imports no Qt, no network module, and nothing that touches `.agentic/`
    (a test checks the source).
12. Tests use synthetic text in `tmp_path` and fake transports only: no real project file, no socket,
    no real service, no secret, no wall-clock.
13. `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .` and
    `python -m mypy src` are green.

## Out of scope

The dialog and its button (COCKPIT-08); editing any key other than an agent's `model`; creating a
missing config; the permissions block; writing `.agentic/`, running `aiw`, or any acceptance.

## Files expected

- src/projectboard/modelconfig.py
- src/projectboard/control.py
- tests/test_modelconfig.py
- tests/test_control.py
- docs/design/cockpit.md

## Verification

- Tiers: v0, v1, v2
- Artifact: internal (no visible result; the dialog that uses it is COCKPIT-08)

## Risks / unknowns

- A regular expression that edits JSON text can match the wrong line if the file's layout changes; the
  "exactly one" rule and the after-validation make that a refusal, not a silent edit.
- `POST /api/location/reload` cancels pending forms in the running service. It is called only from an
  explicit human click (COCKPIT-08) and never from this module.

## Open questions

- (none)

## 5b. Files this task may touch (scope guard)

- `src/projectboard/modelconfig.py`
- `src/projectboard/control.py`
- `tests/test_modelconfig.py`
- `tests/test_control.py`
- `docs/design/cockpit.md`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`

## 7. Last verification output (tail)

```
(from CONFIG-03-20261130-140515.log)
# verify CONFIG-03 @ 2026-11-30T14:05:15
# tiers: v0, v1, v2
# changes: .agentic/quota.log, .opencode/opencode.jsonc, AGENTS.md, DECISIONS.md, PROJECT_RULES.md, README.md, docs/design/cockpit.md, docs/domains/cockpit.md, src/projectboard/cockpit.py, src/projectboard/control.py, tests/test_cockpit.py, tests/test_control.py, .agentic/runs/COCKPIT-04-20261130-125524.log, .agentic/runs/COCKPIT-04-20261130-130959.log, .agentic/runs/COCKPIT-04-20261130-131958.log, .agentic/runs/COCKPIT-06-20261130-132955.log, .agentic/runs/COCKPIT-07-20261130-133836.log, .agentic/runs/COCKPIT-07-20261130-134956.log, .agentic/runs/CONFIG-01-20261130-111238.log, .agentic/runs/CONFIG-02-20261130-135743.log, .agentic/runs/CONFIG-03-20261130-140458.log, .agentic/tasks/COCKPIT-04/CONTEXT.md, .agentic/tasks/COCKPIT-04/EVIDENCE.md, .agentic/tasks/COCKPIT-04/LOG.md, .agentic/tasks/COCKPIT-04/SPEC.md, .agentic/tasks/COCKPIT-04/TASK.yaml, .agentic/tasks/COCKPIT-04/transitions.jsonl, .agentic/tasks/COCKPIT-05/CONTEXT.md, .agentic/tasks/COCKPIT-05/EVIDENCE.md, .agentic/tasks/COCKPIT-05/LOG.md, .agentic/tasks/COCKPIT-05/SPEC.md, .agentic/tasks/COCKPIT-05/TASK.yaml, .agentic/tasks/COCKPIT-05/transitions.jsonl, .agentic/tasks/COCKPIT-06/CONTEXT.md, .agentic/tasks/COCKPIT-06/EVIDENCE.md, .agentic/tasks/COCKPIT-06/LOG.md, .agentic/tasks/COCKPIT-06/SPEC.md, .agentic/tasks/COCKPIT-06/TASK.yaml, .agentic/tasks/COCKPIT-06/transitions.jsonl, .agentic/tasks/COCKPIT-07/CONTEXT.md, .agentic/tasks/COCKPIT-07/EVIDENCE.md, .agentic/tasks/COCKPIT-07/LOG.md, .agentic/tasks/COCKPIT-07/SPEC.md, .agentic/tasks/COCKPIT-07/TASK.yaml, .agentic/tasks/COCKPIT-07/transitions.jsonl, .agentic/tasks/COCKPIT-08/CONTEXT.md, .agentic/tasks/COCKPIT-08/EVIDENCE.md, .agentic/tasks/COCKPIT-08/LOG.md, .agentic/tasks/COCKPIT-08/SPEC.md, .agentic/tasks/COCKPIT-08/TASK.yaml, .agentic/tasks/COCKPIT-08/transitions.jsonl, .agentic/tasks/CONFIG-01/CONTEXT.md, .agentic/tasks/CONFIG-01/EVIDENCE.md, .agentic/tasks/CONFIG-01/LOG.md, .agentic/tasks/CONFIG-01/SPEC.md, .agentic/tasks/CONFIG-01/TASK.yaml, .agentic/tasks/CONFIG-01/transitions.jsonl, .agentic/tasks/CONFIG-02/CONTEXT.md, .agentic/tasks/CONFIG-02/EVIDENCE.md, .agentic/tasks/CONFIG-02/LOG.md, .agentic/tasks/CONFIG-02/SPEC.md, .agentic/tasks/CONFIG-02/TASK.yaml, .agentic/tasks/CONFIG-02/transitions.jsonl, .agentic/tasks/CONFIG-03/CONTEXT.md, .agentic/tasks/CONFIG-03/EVIDENCE.md, .agentic/tasks/CONFIG-03/LOG.md, .agentic/tasks/CONFIG-03/SPEC.md, .agentic/tasks/CONFIG-03/TASK.yaml, .agentic/tasks/CONFIG-03/transitions.jsonl, src/projectboard/modelconfig.py, src/projectboard/transcript.py, src/projectboard/transcript_pane.py, tests/test_modelconfig.py, tests/test_transcript.py, tests/test_transcript_pane.py


===== v0 (format / lint) exit=0 =====
$ python -m ruff check . && python -m ruff format --check .
All checks passed!
119 files already formatted

===== v1 (build / typecheck) exit=0 =====
$ python -m mypy src
Success: no issues found in 9 source files

===== v2 (unit tests) exit=0 =====
$ python -m pytest -q
........................................................................ [ 55%]
.........................................................                [100%]
129 passed in 2.49s
```
