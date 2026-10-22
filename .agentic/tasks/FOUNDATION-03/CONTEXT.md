# CONTEXT: FOUNDATION-03 - ProjectBoard Phase 2: PySide6 read-only board over aiw --json

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: FOUNDATION-03
kind: task
title: "ProjectBoard Phase 2: PySide6 read-only board over aiw --json"
domain: foundation
status: in_review
type: architecture
stack: desktop-python
schema_version: 2
files:
  - DECISIONS.md
  - pyproject.toml
  - ROADMAP.md
  - src/projectboard/model.py
  - src/projectboard/app.py
  - src/projectboard/__main__.py
  - src/projectboard/spike.py
  - tests/test_model.py
  - tests/test_app_smoke.py
  - tests/test_spike.py
candidates:
  - src/projectboard/__init__.py
  - src/projectboard/spike.py
  - tests/test_spike.py
contract_files: []
architecture_change: true
cross_domain: false
api_change: false
confidence: 0.85
related_task: null
attempt_count: 2
verify_cycles: 4
tier: T2
model: null
escalation_history: []
created: "2026-10-21T00:22:32"
updated: "2026-10-21T00:55:36"
quota_cost: 0
spec_hash: b76ddb1dfaf74846
artifact: user_visible
artifact_files:
  DECISIONS.md: docs
  pyproject.toml: infra
  ROADMAP.md: docs
  src/projectboard/model.py: infra
  src/projectboard/app.py: infra
  src/projectboard/__main__.py: infra
  src/projectboard/spike.py: infra
  tests/test_model.py: test
  tests/test_app_smoke.py: test
  tests/test_spike.py: test
artifact_source: "files:"
gates:
  spec_approval: human
  post_build: human
  v4: human
  close: human
gate_reason: "artifact=user_visible: only a human can see the rendered result (raised by SPEC: Artifact: user-visible)"
gate_origin: approval
gates_frozen_at: "2026-10-21T00:24:42"
spec_hash_at_approval: b76ddb1dfaf74846
approved_at: "2026-10-21T00:24:42"
previous_status: in_review
scope_base:
  at: "2026-10-21T00:41:07"
  dirty:
    - .opencode/opencode.jsonc
    - AGENTS.md
    - BRIEF.md
    - DECISIONS.md
    - PROJECT_RULES.md
    - ROADMAP.md
    - docs/domains/README.md
    - docs/domains/foundation.md
    - pyproject.toml
    - src/projectboard/__init__.py
    - src/projectboard/__pycache__/__init__.cpython-311.pyc
    - src/projectboard/__pycache__/spike.cpython-311.pyc
    - src/projectboard/spike.py
    - tests/__pycache__/test_spike.cpython-311-pytest-9.1.1.pyc
    - tests/test_spike.py
last_run:
  path: .agentic/runs/FOUNDATION-03-20261021-005534.log
  result: green
  full: true
  tiers:
    v0: PASS
    v1: PASS
    v2: PASS
  at: "2026-10-21T00:55:36"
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

6 of 10 entries (matched on domain/files, newest if no match)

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

## 2026-10-19 — The spike lives under `src/` + `tests/`, against the kit's "never in the source tree" spike rule

**Status:** accepted

**Alternatives considered:**
- **Verified module**: `src/projectboard/spike.py` + `tests/test_spike.py` + `pyproject.toml`. V0/V1/V2 all produce real evidence; the code is still deleted when the task closes.
- **Bare throwaway script outside the source tree** (kit `docs/04_Scenario_Briefs.md` C8: spike output goes to `LOG.md`, never into the source tree) — honest to the convention, but `pytest` then collects nothing, V2 fails on a non-zero exit, and the only evidence is a pasted table. It also cannot test the failure paths (missing `TASK.yaml`, unresolved kit path) that the data warts make likely.
- **Script under `src/`, no tests** — linted and type-checked, no V2, so the exception paths go unverified.

**Decision:** Put the spike under `src/projectboard/` with a real test file. Deviate from the kit's spike convention, and record the deviation here rather than silently.

**Rationale:** The pipeline can only verify what is under the profile's `paths.source` (`src/**`, `tests/**`), and rule 7 — a claim of success without a run log or a test is not evidence — is a hard rule, while C8 is a convention. A spike whose result the human is asked to trust, drawn from a code path nobody tested, is worse than no spike. The convention's real intent is "*do not keep spike code*", and deletion at close preserves that intent exactly.

**Consequences:** The spike enjoys the same V0–V2 gates as production code, so it is genuinely trustworthy when the human reads it, and the throwaway-ness is enforced by criterion 9 (the verdict must say the code is deleted) rather than by location. Risk: `src/` now contains a module that must not survive the task — its `LOG.md` verdict and the SPEC's out-of-scope list both say so. Anything promoted out of it is rebuilt under a fresh SPEC, never grown in place.

**Generated tasks:** none.

## 4. SPEC

# SPEC: FOUNDATION-03 - ProjectBoard Phase 2: PySide6 read-only board over aiw --json

## Goal

Build the thing the Phase 0 verdict earned: a local desktop window that shows every project's
workflow state, what is waiting on the human, and the exact command to run next. Read-only, one
window, PySide6. It reads the kit's `--json` output and nothing else, so `next_action` is never
re-derived here.

## Contract

- Consumes the kit's machine view (kit `DEC-KIT-2`, added 2026-10-21):
  - `aiw list --all --json` → `{"tasks": [{id, status, type, tier, domain, title, kind, artifact, next_action}]}`
  - `aiw show <ID> --json` → `{"task": {...full task dict...}, "next_action": "..."}`
  - `aiw next --json` → `{"task": <summary>|null, "also_waiting": n}`
- The board invokes `aiw` with `cwd=<project>` (the CLI is cwd-scoped). The kit is resolved from
  `AIW_KIT` or `PATH`, never hardcoded (Q3).
- The board never opens `TASK.yaml`, `config.yaml`, or any other project file to derive state.
- The board makes **no writes** to any project, ever. No `aiw status`, no `close`, no `accept`.
- The dependency added is PySide6 only, recorded in `DECISIONS.md` (P1), pinned in `pyproject.toml`.

## Acceptance criteria

1. `DECISIONS.md` gains exactly one new entry dated 2026-10-21 that chooses **PySide6 desktop**,
   records the alternatives (local stdlib web page, `aiw board` terminal, decide-later), the
   rationale (reuses the `desktop-python` profile, real window and folder picker, matches the
   eventual SmartPhotoAlbum UI), the consequences (a new runtime dependency, packaging owed before
   anyone else runs it), and `Generated tasks: FOUNDATION-03`. No existing entry is edited.
2. `pyproject.toml` declares PySide6 as the only runtime dependency, pinned to the version actually
   installed at build time; `python -c "import PySide6"` succeeds; no other dependency is added.
3. `projectboard.model.discover(root)` returns every `<root>/*/.agentic/tasks/` project sorted by
   name, ignores directories without that path, and raises a clear, catchable error for a missing or
   unreadable root (message names the path, no traceback to the user).
4. `projectboard.model.load_project(project, aiw_cmd)` runs `aiw list --all --json` with
   `cwd=project.path` and returns the tasks as parsed. A non-zero exit, a timeout or invalid JSON is
   captured as a per-project warning; the other projects still load and the window still opens.
5. `projectboard.model.group_by_status(tasks)` groups in the kit's priority order —
   `in_progress, verifying, in_review, approved, specced, draft, needs_design, blocked`, then
   `done, abandoned` — and omits empty groups.
6. `projectboard.model.waiting_on_me(tasks)` returns exactly the tasks in `specced`, `in_review`,
   `blocked` and `needs_design`, each carrying its project name; nothing else is included.
7. `python -m projectboard --root <ROOT>` opens one window containing: a project selector; a task
   table grouped by status; a banner showing the selected task's `next_action` **verbatim** with a
   Copy button that puts exactly that string on the clipboard; a "Waiting on me" view across all
   projects; and a detail pane showing `files:`, `tier`, `type`, `verify_cycles` and the last run
   path from `aiw show --json`.
8. A task whose status is `in_review` is labelled in the UI as waiting on **the human, not an
   agent** (BRIEF §8), wherever it appears.
9. A full session — open, switch projects, click every view, copy the command — leaves every
   project's `.agentic/` tree byte-identical: a hash of every file before and after is unchanged.
10. The board does not parse `TASK.yaml` and does not re-derive `next_action`; the only state source
    is `aiw --json` (grep of `src/projectboard` for `TASK.yaml`/`yaml` returns only comments or
    nothing).
11. `tests/test_model.py` covers discovery, JSON parsing, the error paths (bad exit, bad JSON,
    missing root), grouping order and `waiting_on_me`, using a fake `aiw` script written to
    `tmp_path`; `tests/test_app_smoke.py` builds the window with `QT_QPA_PLATFORM=offscreen` against
    a fake model and asserts the banner text, the grouped rows, the "waiting on the human" label and
    that Copy places the exact `next_action` on the clipboard. Both are deterministic: no network,
    no wall-clock, no real projects.
12. The throwaway spike is deleted — `src/projectboard/spike.py` and `tests/test_spike.py` are gone —
    and `ROADMAP.md` no longer lists `SPIKE-CLEANUP`; V0–V2 stay green on the new tests alone.

## Out of scope

- Any write surface: approve, block, verify, accept, close. `close`/`done` is never a button
  (decided 2026-10-19).
- Phase 3 actions, packaging, an installer, code signing, or running on a second machine.
- The local web page and the `aiw board` terminal option (the stack is decided).
- Changes to the kit's `--json` shape (already implemented and tested in `DEC-KIT-2`).
- Rendering `CONTEXT.md` whole, editing SPECs, roadmaps or decisions from the UI.
- Persisting verifier findings to `REVIEW.md` (a kit convention change, raised separately).
- Any network call, telemetry, account or notification.

## Files expected

- `DECISIONS.md` — the PySide6 entry
- `pyproject.toml` — the PySide6 dependency
- `ROADMAP.md` — drop the now-done `SPIKE-CLEANUP` item
- `src/projectboard/model.py` (new) — discovery, `aiw --json` calls, grouping, waiting-on-me
- `src/projectboard/app.py` (new) — the PySide6 window
- `src/projectboard/__main__.py` (new) — `--root` entry point
- `src/projectboard/spike.py` (delete) — superseded by the board
- `tests/test_model.py` (new)
- `tests/test_app_smoke.py` (new)
- `tests/test_spike.py` (delete) — tests the deleted spike

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
  <!-- Only a human can see whether the window is usable; this forces V4. -->
- Manual (V4):
  1. `python -m projectboard --root "C:\Users\PC\Documents\ARCA9_Projects"` and confirm the window
     lists both projects and their tasks.
  2. Open "Waiting on me" and confirm it shows exactly the tasks needing you, with the project name.
  3. Select an `in_review` task and confirm it says waiting on the human, not an agent.
  4. Copy the next command, paste it somewhere, and confirm it is character-identical to
     `aiw show <ID> --json`'s `next_action`.
  5. Confirm the window never writes: `.agentic/` hashes are unchanged after the session.

## Risks / unknowns

- PySide6 is a large install and is not currently installed; if the pinned version is unavailable,
  pin the nearest available 6.x and record it in the decision entry rather than leaving it floating.
- `mypy` against PySide6 can be noisy; keep the model pure Python and type-checked, and keep the
  view thin so a `# type: ignore` is never needed to hide logic.
- Offscreen Qt on Windows is usually reliable but the clipboard can be platform-dependent; if the
  offscreen clipboard is unavailable, test the copy slot's return value and keep the V4 clipboard
  check as the human's.
- The board is useless until the kit on `PATH` has `--json`; this was added today (DEC-KIT-2), and
  the read model must fail loudly if the installed kit is older.
- Deleting the spike removes the only consumer of the kit's private functions; that is the point,
  but it means the board's fake-`aiw` tests must be good enough to catch a shape change.

## Open questions

- (none)

## 5. Candidate files (deterministic symbol search, source scope only)

- `src/projectboard/__init__.py`
- `src/projectboard/spike.py`
- `tests/test_spike.py`

## 5b. Files this task may touch (scope guard)

- `DECISIONS.md`
- `pyproject.toml`
- `ROADMAP.md`
- `src/projectboard/model.py`
- `src/projectboard/app.py`
- `src/projectboard/__main__.py`
- `src/projectboard/spike.py`
- `tests/test_model.py`
- `tests/test_app_smoke.py`
- `tests/test_spike.py`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`

## 7. Last verification output (tail)

```
(from FOUNDATION-03-20261021-005534.log)
# verify FOUNDATION-03 @ 2026-10-21T00:55:34
# tiers: v0, v1, v2
# changes: .agentic/config.yaml, .agentic/quota.log, .agentic/runs/FOUNDATION-01-20261020-003413.log, .agentic/runs/FOUNDATION-01-20261020-004806.log, .agentic/runs/FOUNDATION-01-20261020-005314.log, .agentic/runs/FOUNDATION-01-20261020-005853.log, .agentic/runs/FOUNDATION-01-20261020-151543.log, .agentic/runs/FOUNDATION-01-20261020-153709.log, .agentic/runs/FOUNDATION-01-20261020-154225.log, .agentic/runs/FOUNDATION-01-20261020-154607.log, .agentic/runs/FOUNDATION-01-20261020-155706.log, .agentic/runs/FOUNDATION-02-20261020-220140.log, .agentic/runs/FOUNDATION-02-20261020-221121.log, .agentic/runs/FOUNDATION-02-20261021-000120.log, .agentic/runs/FOUNDATION-02-20261021-000655.log, .agentic/runs/FOUNDATION-02-20261021-000734.log, .agentic/runs/FOUNDATION-03-20261021-004541.log, .agentic/runs/FOUNDATION-03-20261021-004643.log, .agentic/runs/FOUNDATION-03-20261021-004705.log, .agentic/setup-brief.md, .agentic/tasks/FOUNDATION-01/CONTEXT.md, .agentic/tasks/FOUNDATION-01/EVIDENCE.md, .agentic/tasks/FOUNDATION-01/HANDOFF.md, .agentic/tasks/FOUNDATION-01/LOG.md, .agentic/tasks/FOUNDATION-01/SPEC.md, .agentic/tasks/FOUNDATION-01/TASK.yaml, .agentic/tasks/FOUNDATION-01/transitions.jsonl, .agentic/tasks/FOUNDATION-02/CONTEXT.md, .agentic/tasks/FOUNDATION-02/EVIDENCE.md, .agentic/tasks/FOUNDATION-02/HANDOFF.md, .agentic/tasks/FOUNDATION-02/LOG.md, .agentic/tasks/FOUNDATION-02/SPEC.md, .agentic/tasks/FOUNDATION-02/TASK.yaml, .agentic/tasks/FOUNDATION-02/transitions.jsonl, .agentic/tasks/FOUNDATION-03/CONTEXT.md, .agentic/tasks/FOUNDATION-03/EVIDENCE.md, .agentic/tasks/FOUNDATION-03/LOG.md, .agentic/tasks/FOUNDATION-03/SPEC.md, .agentic/tasks/FOUNDATION-03/TASK.yaml, .agentic/tasks/FOUNDATION-03/transitions.jsonl, DECISIONS.md, ROADMAP.md, pyproject.toml, src/projectboard/__main__.py, src/projectboard/__pycache__/__main__.cpython-311.pyc, src/projectboard/__pycache__/app.cpython-311.pyc, src/projectboard/__pycache__/model.cpython-311.pyc, src/projectboard/app.py, src/projectboard/model.py, tests/__pycache__/test_app_smoke.cpython-311-pytest-9.1.1.pyc, tests/__pycache__/test_model.cpython-311-pytest-9.1.1.pyc, tests/test_app_smoke.py, tests/test_model.py


===== v0 (format / lint) exit=0 =====
$ python -m ruff check . && python -m ruff format --check .
All checks passed!
28 files already formatted

===== v1 (build / typecheck) exit=0 =====
$ python -m mypy src
Success: no issues found in 4 source files

===== v2 (unit tests) exit=0 =====
$ python -m pytest -q
............                                                             [100%]
12 passed in 0.84s
```
