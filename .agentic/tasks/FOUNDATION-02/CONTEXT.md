# CONTEXT: FOUNDATION-02 - Docs cleanup: replace kit template text in AGENTS/PROJECT_RULES/ROADMAP/DECISIONS and record the Phase 0 verdict (GUI earned) plus the pending work

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: FOUNDATION-02
kind: task
title: "Docs cleanup: replace kit template text in AGENTS/PROJECT_RULES/ROADMAP/DECISIONS and record the Phase 0 verdict (GUI earned) plus the pending work"
domain: foundation
status: draft
type: normal
stack: desktop-python
schema_version: 2
files:
  - AGENTS.md
  - PROJECT_RULES.md
  - ROADMAP.md
  - DECISIONS.md
candidates:
  - src/projectboard/spike.py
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
created: "2026-10-20T19:25:23"
updated: "2026-10-20T19:25:23"
quota_cost: 0
spec_hash: 8240b90092b888e4
```

## 1. Project rules

# PROJECT_RULES.md — ProjectBoard

Invariants for this project. `aiw ctx` includes this file in every `CONTEXT.md`. Rules are cited by
ID (e.g. `A1`) in SPECs, reviews and escalations. Breaking a rule requires a `DECISIONS.md` entry.

<EDIT: 2–3 sentences on what ProjectBoard is, its primary language/framework, and the one thing it
must never get wrong.>

---

## Scope

- **S1.** Work only on what is in `<EDIT: source root(s) of this project>`. Rationale: the source tree is the only place a reviewer can see.
- **S2.** Do not add features that no SPEC asked for. Rationale: unrequested work has no acceptance criteria, so it cannot be verified.
- **S3.** Anything touching `<EDIT: irreversible area — migrations, deploys, payments, prod config>` is human-only. Rationale: it cannot be undone and cannot be verified by the agent.
- **S4.** One task in flight. Rationale: parallel work multiplies context reload cost (WIP = 1).
- **S5.** Out-of-scope intuition goes to `ROADMAP.md`, not into the diff. Rationale: captured ideas survive; drive-by edits do not.

## Architecture rules

- **A1.** `CONTRACT_FILES` (`<EDIT: e.g. openapi.yaml, public interfaces, shared types, headers>`) are contracts. Changing one requires `type: contract` and a decision entry. Rationale: every caller is affected, so the change is design, not implementation.
- **A2.** Dependencies point inward: `<EDIT: UI → domain → data, or your layering>`. Rationale: reversing the arrows couples the editable layer to the generated/unstable one.
- **A3.** No business logic in `<EDIT: e.g. views, controllers, Blueprints>`. Rationale: it becomes untestable at V2.
- **A4.** New subsystem or cross-domain change → Architect first. Rationale: decomposition is design work the Builder cannot do.
- **A5.** Never edit generated, vendored or binary files (`<EDIT: e.g. dist/, node_modules/, *.uasset>`). Rationale: the pipeline cannot attribute the failure and the next build overwrites it.
- **A6.** State lives in `.agentic/`. Rationale: any model on any day must resume from files.

## Code quality

- **Q1.** Follow the existing style in `<EDIT: style guide / linter config>`. Rationale: local consistency beats personal preference.
- **Q2.** No dead code, no commented-out blocks, no `TODO` without a task ID. Rationale: untracked debris is indistinguishable from intent.
- **Q3.** No absolute paths and no environment-specific values in source. Rationale: they break on every machine but the author's.
- **Q4.** Functions stay under `<EDIT: e.g. 40 lines>`; files under `<EDIT: e.g. 400 lines>`. Rationale: reviewability is a hard requirement, not a preference.
- **Q5.** Public behaviour is documented where it is defined. Rationale: docs next to code do not rot.

## Data & secrets

- **D1.** No secret, key, token or password in source, tests, fixtures or logs. Rationale: git history is forever.
- **D2.** Secrets come from `<EDIT: env vars / secret store>`, injected at runtime. Rationale: rotation must not require a code change.
- **D3.** `<EDIT: e.g. user data / PII / payment data>` is never logged. Rationale: logs are the least-protected copy of your data.
- **D4.** Schema changes are migrations, and migrations are human-only. Rationale: data loss is irreversible.
- **D5.** Test data is synthetic. Rationale: production data in a dev database is a breach waiting to happen.

## Dependencies

- **P1.** Do not add a dependency without a `DECISIONS.md` entry. Rationale: a dependency is a permanent contract with a stranger.
- **P2.** Prefer the standard library and what is already installed. Rationale: every package is supply-chain surface.
- **P3.** Pin versions; commit the lockfile. Rationale: reproducible builds are the baseline for V1.
- **P4.** No dependency `<EDIT: e.g. abandoned >12 months ago, GPL in a proprietary product>`. Rationale: an unmaintained or mislicensed dependency is a future forced migration.

## Testing

- **T1.** Test-visible behaviour must be tested. Rationale: a change that adds logic and no test is incomplete.
- **T2.** Tests are deterministic — no network, no wall-clock, no ordering assumptions. Rationale: a flaky V2 trains you to ignore red.
- **T3.** New logic → at least one success case and one failure case. Rationale: the failure path is where bugs live.
- **T4.** Never skip, delete or weaken a failing test to make the pipeline green. Rationale: that converts a real failure into a silent one.
- **T5.** Coverage floor: `<EDIT: e.g. no drop on changed lines>`. Rationale: a floor catches regressions without demanding a number nobody believes.

## Definition of Done

A task is `done` only when **all** of the following hold. The agent may not set `done`; only a human can.

- **DD1.** V0–V3 green, with a run log in `.agentic/runs/`.
- **DD2.** Verifier pass in a fresh context, findings addressed or explicitly dismissed.
- **DD3.** V4 manual acceptance performed by the human (`<EDIT: exact acceptance steps>`).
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

(no docs/domains/foundation.md yet - consider creating it, that is how this context gets cheaper next time)

## 3. Decisions that constrain this task

5 of 9 entries (matched on domain/files, newest if no match)

## <YYYY-MM-DD> — <topic>
**Status:** accepted | superseded by <entry topic or date>
**Alternatives considered:**
- <option A> — <trade-off>
- <option B> — <trade-off>
**Decision:** <what was chosen, in one or two sentences.>
**Rationale:** <why this option beat the others, referencing the trade-offs above.>
**Consequences:** <what this commits us to; what becomes harder; what it constrains later.>
**Generated tasks:** <task IDs, or "none">
```

---

> The single entry below is the kit's `templates/DECISIONS.md` worked example, not a decision this project
> made. It is removed by the docs task that follows `FOUNDATION-01`; nothing above it depends on it.

## 2026-10-19 — Stack for the board: deferred to the spike verdict

**Status:** accepted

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

# SPEC: FOUNDATION-02 - Docs cleanup: replace kit template text in AGENTS/PROJECT_RULES/ROADMAP/DECISIONS and record the Phase 0 verdict (GUI earned) plus the pending work

## Goal

The project's four control files still carry the kit's placeholder markers and template examples
(`AUTH-01`, the worked `DECISIONS.md` examples), and nothing on disk records what `FOUNDATION-01`
decided. After this task a reader — human or model — gets the truth from the files alone: what
ProjectBoard is, what its invariants are, what the Phase 0 verdict was, and what the next pieces of
work are, each traceable to a decision. No code changes.

## Contract

- No contract change. `aiw` does not parse these files structurally; it only concatenates
  `PROJECT_RULES.md` and the task's domain doc into `CONTEXT.md`, so the wording is read by every
  later agent and must be short and true.
- Every existing rule ID (`S1`–`S5`, `A1`–`A6`, `Q1`–`Q5`, `D1`–`D5`, `P1`–`P4`, `T1`–`T5`,
  `DD1`–`DD6`, `E1`–`E5`) keeps its number and section. No rule is added, removed or renumbered.
- `AGENTS.md` keeps the loop, roles, hard rules, commands and state sections verbatim; only the
  identity sentence changes. `ROADMAP.md` and `DECISIONS.md` keep their kit-defined header and entry
  format.
- The Phase 0 verdict is quoted, not paraphrased: outcome **(b) "GUI earned"**, as entered by the
  human at `2026-10-20T14:09:50` in `.agentic/tasks/FOUNDATION-01/LOG.md`.

## Acceptance criteria

1. No placeholder marker (the kit's angle-bracket EDIT token) remains in `AGENTS.md`, `PROJECT_RULES.md`, `ROADMAP.md`, `DECISIONS.md` or
   `docs/domains/foundation.md`. *(evidence: a case-insensitive search for the EDIT token over the five files
   returns nothing.)*
2. `AGENTS.md`'s opening paragraph is one sentence that names ProjectBoard as a local, read-only
   dashboard over the workflow state of one or more projects, states it is written in Python, and
   states the one thing it must never do: write project state or substitute for a human gate. Every
   other line of `AGENTS.md` is unchanged. *(evidence: diff of `AGENTS.md` touches only the identity
   paragraph.)*
3. `PROJECT_RULES.md` keeps all 41 rule IDs and their sections, and every placeholder is replaced by
   a project-specific statement consistent with the accepted entries in `DECISIONS.md`. In
   particular: source roots are `src/**` and `tests/**` (S1); the read-only invariant is explicit —
   no task, at any phase, writes another project's files, and from Phase 3 the only write path is
   `aiw` with `cwd=<project>` (A1/A3); the kit's `--json` output is the contract the board consumes,
   so no code here parses `TASK.yaml` (A1, decided 2026-10-19); generated files are `.agentic/runs/**`,
   `CONTEXT.md`, `HANDOFF.md` and `EVIDENCE.md` (A5); secrets and the project root come from
   environment/config, never source (D2/Q3); V4 steps live in each SPEC because the inherited
   profile's acceptance list is another project's (DD3). *(evidence: reading the file against
   `DECISIONS.md`; no placeholder token; IDs unchanged by count and name.)*
4. `ROADMAP.md` contains no auth-template items (`AUTH-01`…`AUTH-04`, OAuth, password reset, admin
   impersonation). Its themes, Now, Next and Later sections describe this project: the Phase 2
   read-only board, the kit's `--json` contract task as its prerequisite, the open GUI stack decision,
   deletion of the Phase 0 spike code once Phase 2 supersedes it, the unpersisted-verifier-findings
   (`REVIEW.md`) kit item, and Phase 3 actions marked later. Every line is one item,
   `<ID or slug> — <outcome>`; no state is stored there. *(evidence: reading the file; grep for
   `AUTH-` returns nothing.)*
5. `DECISIONS.md` no longer contains either template entry (the worked example headed
   "Stack for the board: deferred to the spike verdict" carries a note saying it is the kit template,
   and the bottom entry headed "Session storage: httpOnly cookie vs localStorage" belongs to another
   project). It gains exactly one new entry dated 2026-10-20, in the file's own format, which
   records: the Phase 0 verdict (b) "GUI earned" and what was observed; that the spike's throwaway
   code is deleted by the Phase 2 task that supersedes it, not by this task (deleting it now would
   leave V2 with nothing to run); that the GUI stack decision and the kit `--json` contract task are
   the two open prerequisites for Phase 2; and that the template text is now cleaned up. The seven
   accepted decisions from 2026-10-19 remain intact and unedited. *(evidence: reading the file;
   entry count and headings; the verdict sentence is present; no template note remains.)*
6. `docs/domains/foundation.md` exists, is short (≤ 40 lines), and states the invariants a later
   agent needs for this domain: read-only; `next_action` is owned by the kit and never re-derived
   here; no direct `TASK.yaml` parsing once `--json` exists; `in_review` means waiting on the human.
   *(evidence: reading the file.)*
7. The change touches only the five files in `## Files expected`; no code, tests, `.agentic/**`
   configuration or `docs/domains/README.md` changes. `pytest -q` still reports the existing 21
   passing tests, so V0–V2 stay green for the reason they were green before. *(evidence: `git status
   --porcelain` plus the run log.)*

## Out of scope

- Deleting `src/projectboard/spike.py` or `tests/test_spike.py`. It was meant to be thrown away after
  the verdict, but deleting it now leaves `pytest` with nothing to collect (exit 5) and V2 red; the
  Phase 2 task that replaces it deletes it, and the new `DECISIONS.md` entry says so.
- Choosing the GUI stack (PySide6 vs local web page). That is a human decision and its own
  `DECISIONS.md` entry; Phase 2 cannot start before it.
- Adding `--json` to the kit. That is a `type: contract` task against
  `C:\Users\PC\Desktop\Agentic Workflow Kit\tools\aiw.py`, a shared human-owned file, not this repo.
- Any code, test, dependency or `pyproject.toml` change.
- Rewriting `docs/domains/README.md`, `BRIEF.md` or the SPECs of other tasks.
- Editing `.agentic/config.yaml` (human-owned, rule 3 everywhere).
- Recording anything as `done` on the human's behalf.

## Files expected

- `AGENTS.md`
- `PROJECT_RULES.md`
- `ROADMAP.md`
- `DECISIONS.md`
- `docs/domains/foundation.md` (new)

## Verification

- Tiers: v0, v1, v2
- Artifact: internal (the `files:` list classifies as `docs`, so `close=auto`; no V4 gate)
- Manual (V4): none — this is prose, and the verifier can check every criterion by reading. The human
  still reads the diff before it is merged.

## Risks / unknowns

- `PROJECT_RULES.md` is copied into every future `CONTEXT.md`, so a wrong invariant propagates. Keep
  additions terse and tie each one to an existing decision rather than inventing policy.
- The layering rule (A2) must stay stack-neutral until the GUI stack is chosen; naming widgets or a
  web framework now would pre-empt the human's decision. It should say only that view code renders a
  read model and never reads workflow files itself.
- Removing the two template `DECISIONS.md` entries must not touch the seven accepted 2026-10-19
  entries: the roadmap and future tasks cite them.
- The roadmap is direction, not commitment. Do not create tasks from it here, and do not imply the
  kit `--json` work is scheduled in this repo.
- A docs-only task produces no behaviour change, so its evidence is inspection, not tests. The risk is
  a green pipeline proving nothing about the prose; the acceptance criteria are written to be checked
  line by line for that reason.

## Open questions

- (none)

## 5. Candidate files (deterministic symbol search, source scope only)

- `src/projectboard/spike.py`

## 5b. Files this task may touch (scope guard)

- `AGENTS.md`
- `PROJECT_RULES.md`
- `ROADMAP.md`
- `DECISIONS.md`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`
