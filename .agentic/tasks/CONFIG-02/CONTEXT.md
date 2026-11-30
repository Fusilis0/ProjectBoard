# CONTEXT: CONFIG-02 - Cheapest verified model per tier in the project OpenCode config, with the decision that lets the board write it

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: CONFIG-02
kind: task
title: Cheapest verified model per tier in the project OpenCode config, with the decision that lets the board write it
domain: config
status: draft
type: normal
stack: desktop-python
schema_version: 2
files:
  - .opencode/opencode.jsonc
  - DECISIONS.md
  - PROJECT_RULES.md
  - AGENTS.md
  - docs/domains/cockpit.md
  - docs/design/cockpit.md
candidates:
  - src/projectboard/__main__.py
  - src/projectboard/cockpit.py
  - src/projectboard/control.py
contract_files: []
architecture_change: false
cross_domain: false
api_change: false
confidence: 0.85
related_task: null
attempt_count: 0
verify_cycles: 0
tier: T1
model: null
escalation_history: []
created: "2026-11-30T13:56:18"
updated: "2026-11-30T13:56:18"
quota_cost: 0
spec_hash: e843c5d51e6f9a0e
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

## 2. Domain: config

(no docs/domains/config.md yet - consider creating it, that is how this context gets cheaper next time)

## 3. Decisions that constrain this task

5 of 14 entries (matched on domain/files, newest if no match)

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

## 2026-10-19 — The `desktop-python` profile stays in the kit; the machine dependency is accepted

**Status:** accepted

**Alternatives considered:**
- **Accept the machine dependency** — the profile resolves because `.agentic/config.yaml` says `stack: desktop-python` and the kit is on this machine. A fresh clone elsewhere fails at `aiw new`.
- **Commit a copy of the profile into `.agentic/profiles/`** — self-contained repo. Forks the profile, so kit updates stop reaching this project and the forked copy freezes SmartPhotoAlbum-specific content in place.

**Rationale:** The kit already implements the fallback (`profiles_dir()` prefers `KIT_ROOT/tools/profiles` and falls back to `.agentic/profiles`), so a per-project copy is a supported escape hatch rather than the normal path — and using it would make two sources of truth for one stack. The real hazard is not portability, it is that this profile's `paths.contract` and `acceptance` list are SmartPhotoAlbum's (synthetic photos, thumbnails, its decision 6). Forking would freeze that into ProjectBoard and hide it; accepting the dependency keeps it visible in one place.

**Consequences:** This project builds on this machine only, and a fresh clone needs the kit present before `aiw new` or `aiw verify` work. The profile's `acceptance` list is not this project's, so any task here writes its V4 steps into its own SPEC instead of relying on the profile — `FOUNDATION-01` does exactly that. The profile's `contract` paths (`src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`) do not exist here and are never touched. `.agentic/config.yaml` remains human-owned and unedited.

**Generated tasks:** none. Revisit if this project is ever built on a second machine.

## 4. SPEC

# SPEC: CONFIG-02 - Cheapest verified model per tier in the project OpenCode config, and the decision that lets the board write it

## Goal

The human wants the cheapest model that can still do each tier's work. The verified map of
2026-11-30 goes into the project's `.opencode/opencode.jsonc`. The board's Models dialog (COCKPIT-08)
will write that one file, so the rule that forbids the board from writing config changes here first,
with a decision entry.

Prices are per 1M tokens, input / output, from the live `/api/model` catalog on 2026-11-30.

## Contract

- `.opencode/opencode.jsonc`, the `agents` map becomes:
  - `worker`: `opencode/claude-haiku-5-5` (0.10 / 0.50)
  - `designer`: `opencode/claude-haiku-5-5#high` (same price, high reasoning variant)
  - `verifier`: `opencode/gpt-6-luna` (0.10 / 0.50; a different model from the worker, so the review
    shares no blind spots)
  - `technical-designer`: `opencode/muse-ember-1.0` (0.10 / 0.50)
  - `scout`: `opencode/mimo-v2.6-flash-free` (free)
  - `scribe`: `opencode/flint-40b-free` (free)
  - `external_directory` stays `deny` (CONFIG-01); every other permission is unchanged.
  - The tier comment block and the `worker` comment describe this map and its prices. The file stays
    valid JSONC (comments allowed, no trailing commas).
- `DECISIONS.md`: two new entries at the top, dated `2026-11-30`:
  1. **The board may write the project's OpenCode model config, and nothing else.** It supersedes, in
     part, the 2026-11-29 boundary's "no config change" line. The only file is
     `.opencode/opencode.jsonc`, the only field is an agent's `model` string, the write is validated
     before and after, and it happens only on an explicit click in the Models dialog. Alternatives:
     keep the board read-only and have the human edit JSONC by hand (rejected: the human does not use
     a terminal); let the board edit any config (rejected: too wide).
  2. **Cheapest verified model per tier in the project config.** Records the map above, its prices,
     and the reason for each choice. Kit-side note: the kit's global agent files under
     `~/.config/opencode/agents/*.md` and the kit's `docs/05_Model_and_Quota_Policy.md` are outside
     this project. `external_directory: deny` blocks the board's access to them, and this project's
     config overrides them. This entry does not edit them; the kit owner mirrors the map there.
- `PROJECT_RULES.md`: S3 names the one exception ("the Models dialog may write
  `.opencode/opencode.jsonc`; nothing else in another project or in `.agentic/`"), and a new rule S6
  states the write rule (one file, one field, validated, on an explicit click, never `.agentic/`, never
  `aiw`, never acceptance).
- `AGENTS.md`: project rule 1 gets the same exception in one sentence.
- `docs/domains/cockpit.md`: invariant C1 gets the same exception.
- `docs/design/cockpit.md`: the "must not" list and the "Out of scope" line agree with the decision:
  changing the project's OpenCode config from the board is out of scope **except** through the Models
  dialog.

## Acceptance criteria

1. The `agents` map in `.opencode/opencode.jsonc` is exactly the six values above, and the tier comment
   and the `worker` comment match it.
2. `external_directory` is still `deny`, and no other permission entry changed.
3. The file parses as JSONC: a comment-stripped copy is valid JSON. Checked in the build with a
   one-line Python parse, recorded in `LOG.md`.
4. The live catalog (`GET /api/model`, 2026-11-30) lists each of the six model IDs as enabled.
5. The two `DECISIONS.md` entries each have Status, Alternatives considered, Decision, Rationale,
   Consequences and Generated tasks, and the second names the kit-side mapping.
6. `PROJECT_RULES.md` S3 and S6, `AGENTS.md` rule 1, `docs/domains/cockpit.md` C1 and
   `docs/design/cockpit.md` (must-not list and Out of scope) say the same thing about the one
   exception, and none of them permits writing `.agentic/`, running an `aiw` write, or recording
   acceptance.
7. `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .` and
   `python -m mypy src` are green. No code changed.

## Out of scope

Writing the config from the board (COCKPIT-08); editing the kit's agent files or `docs/05`; any new
paid model beyond this map; any permission change; reloading the running service (COCKPIT-08 shows
that as an explicit step).

## Files expected

- .opencode/opencode.jsonc
- DECISIONS.md
- PROJECT_RULES.md
- AGENTS.md
- docs/domains/cockpit.md
- docs/design/cockpit.md

## Verification

- Tiers: v0, v1, v2 (no code changes; they confirm nothing else broke)
- Artifact: internal (config and docs)
- Parse check: strip `//` and `/* */` comments outside strings, then `json.loads` the file; the
  agents map is printed and compared with the six values.

## Risks / unknowns

- Prices and model availability drift. The map is a verified snapshot of 2026-11-30; the Models
  dialog shows live prices so the human can change it.
- The config change takes effect in the running OpenCode service only after a reload; COCKPIT-08 says
  so in the UI. Until then the service may still use the old models.
- CONFIG-01 (in review, awaiting the human's look) set the verifier to `beam-free#high`; this task
  supersedes that model choice. CONFIG-01's `external_directory` deny is kept.

## Open questions

- (none)

## 5. Candidate files (deterministic symbol search, source scope only)

- `src/projectboard/__main__.py`
- `src/projectboard/cockpit.py`
- `src/projectboard/control.py`

## 5b. Files this task may touch (scope guard)

- `.opencode/opencode.jsonc`
- `DECISIONS.md`
- `PROJECT_RULES.md`
- `AGENTS.md`
- `docs/domains/cockpit.md`
- `docs/design/cockpit.md`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`
