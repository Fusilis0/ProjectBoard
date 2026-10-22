# CONTEXT: FOUNDATION-01 - ProjectBoard Phase 0 spike: throwaway terminal table of aiw task state across projects

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: FOUNDATION-01
kind: spike
title: "ProjectBoard Phase 0 spike: throwaway terminal table of aiw task state across projects"
domain: foundation
status: in_review
type: normal
stack: desktop-python
files:
  - pyproject.toml
  - src/projectboard/__init__.py
  - src/projectboard/spike.py
  - tests/test_spike.py
candidates: []
contract_files: []
architecture_change: false
cross_domain: false
api_change: false
confidence: 0.85
related_task: null
attempt_count: 0
verify_cycles: 4
tier: T1
model: null
escalation_history: []
created: "2026-10-19T21:30:01"
updated: "2026-10-20T00:58:54"
quota_cost: 0
spec_hash: dce3593bcaeda52e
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

# SPEC: FOUNDATION-01 — ProjectBoard Phase 0 spike: throwaway terminal table of aiw task state across projects

> Phase 0 of `BRIEF.md` §8, and the "do this before building anything" step of §10.
> Throwaway. Its product is a written verdict, not software.

## Goal

Answer one question and write the answer down: **does a single terminal table — `project | id | status |
waiting on | next action`, for every task across every project — already give the human ~80% of what
ProjectBoard exists to provide?** (`BRIEF.md` §10.)

One command prints that table for every project found under a root. The human runs it against the real
`ARCA9_Projects` root, reads it, and records which of §10's two outcomes happened:

- **(a)** it is ~80% of what I wanted → no GUI, and `BRIEF.md` §6 option 3 (`aiw board` as a subcommand,
  or an extension of it) becomes the answer; or
- **(b)** I kept wanting to *click* → the GUI is earned, and now we know which columns mattered.

The spike's deliverable is that verdict, appended to `LOG.md` with `aiw log` and quoting the output the
human actually saw. The code is deleted afterwards either way (§8 Phase 0: "Delete it after").

A successful spike is one that produces a trustworthy table **and** an honest verdict. A spike that
produces a pretty table and no verdict has produced nothing; so has one that drifts from the CLI's own
definition of "what do I do next", because then it is testing a fiction.

## Contract

**No existing contract changes.** Nothing outside `src/projectboard/` imports this module, no
`contract_files:` entry is touched, and `TASK.yaml`, `SPEC.md`, `LOG.md` and `.agentic/config.yaml` are
read-only to this task.

### New *read* interface against the kit — the reason §5's `--json` task exists

The headline column is the exact next-action command. `aiw.py` already computes it
(`_derive_next_action(task) -> str`, ~line 1655) and the kit already owns the task schema. Re-typing that
mapping table into this repo would create a second source of truth that silently rots — precisely the
failure §5 warns about. So the spike **loads the kit's `aiw.py` by path and calls it**:

| Kit symbol | Used for |
|---|---|
| `load_yaml(text) -> dict` | parse `TASK.yaml` with the same parser the CLI uses |
| `_derive_next_action(task: dict) -> str` | the `next action` column, character for character |

Rules that make this legitimate:

- The kit path is resolved from the required `--kit` argument. It is **never** hardcoded (Q3) and never
  written into a file.
- `AIW_KIT` is **not** consulted. The spike takes an explicit path only, so every run is reproducible.
- The load is a plain `importlib.util.spec_from_file_location` load. **No subprocess. No `cwd`-scoped
  invocation.** `BRIEF.md` §4.1: v1 reads files and shells out to nothing.
- Importing two private functions is a **stopgap, valid only because this code is thrown away**. Phase 2
  must consume `aiw list/show/next --json` instead (§11.2, decided 2026-10-19: the `--json` change
  belongs in the kit as its own `type: contract` task). This spike is the evidence for that task's
  existence, and it must say so in its `LOG.md` verdict.

### Public surface of the spike module (the only thing tests and the CLI touch)

```python
Kit          # loaded aiw.py; exposes load_yaml(text) and derive_next_action(task) -> str
TaskRow      # dataclass: project: str, id: str, status: str, waiting_on: str, next_action: str
waiting_on(status: str) -> str            # -> "human" | "agent" | "nobody"; never raises
parse_kit(path: Path) -> Kit              # raises KitError with a human-readable message
rows_for_project(project_dir: Path, kit: Kit) -> tuple[list[TaskRow], list[str]]   # (rows, warnings)
collect(root: Path, kit: Kit) -> tuple[list[TaskRow], list[str]]
render(rows: list[TaskRow]) -> str
main(argv: Sequence[str] | None = None) -> int     # 0 ok, 2 usage/kit error
```

`waiting_on` is a **fixed table**, not an inference:

| `waiting_on` | statuses | why |
|---|---|---|
| `human` | `draft`, `specced`, `in_review`, `blocked`, `needs_design` | `draft` needs a SPEC, `specced` needs approval, `in_review` needs review + V4 + close, the other two need a decision |
| `agent` | `approved`, `in_progress`, `verifying` | a builder or the pipeline is the one who moves it |
| `nobody` | `done`, `abandoned` | terminal |

An unrecognised or missing `status` maps to `human`. The rule is: **fail toward the human, never toward
"an agent will do it"** — an unlabelled task that quietly reads as "an agent's job" is the exact confusion
§8 Phase 2 says is the most common one observed in practice.

### Discovery

Projects are the directories directly under `--root`, plus `--root` itself, that contain a
`.agentic/tasks/` **directory**. Tasks are the `TASK.yaml` files one level below that.

Discovery deliberately does **not** key off `.agentic/config.yaml`, although §11.3 names it: that file is
declared human-owned by rule 3 of every project's `AGENTS.md` and this task never opens it, not even to
test for its existence. A directory check gives the same answer without touching it.

### Read-only

The module opens files for reading and prints to stdout/stderr. It creates, modifies and deletes nothing.
No network. No telemetry. No subprocess. The only write in this whole task is the human's `aiw log`
(criterion 9), which is the CLI's own append path.

## Acceptance criteria

1. `python -m projectboard.spike --root <ROOT> --kit <AIW> ` prints one header row and exactly one row per
   `TASK.yaml` found at `<ROOT>/*/.agentic/tasks/*/TASK.yaml` and `<ROOT>/.agentic/tasks/*/TASK.yaml`, with
   the columns `project | id | status | waiting on | next action`. *(evidence: V2 test over a synthetic tree)*
2. For every row, `next action` is byte-identical to what the kit's own `_derive_next_action` returns for
   that task. *(evidence: V2 test that loads the real kit and compares, `==`, per row)*
3. Every row's `waiting on` matches the table above; in particular a task with `status: in_review` is
   `human`, and a task with an unknown or missing `status` is `human` and also raises a warning line on
   stderr. *(evidence: V2 test)*
4. Rows are ordered deterministically: by project name, then by the CLI's own priority
   (`in_progress, verifying, in_review, approved, specced, draft, needs_design, blocked`), then terminal
   states (`done`, `abandoned`), then by `id`. Two runs over the same tree produce identical output.
   *(evidence: V2 test, two runs compared)*
5. A project containing zero tasks contributes zero rows and raises nothing. *(evidence: V2 test)*
6. A `TASK.yaml` that is unparseable, or parses without an `id`, is skipped with a warning on stderr and
   **does not** hide the other tasks in that same project. Exit code stays `0`. *(evidence: V2 test with a
   deliberately broken file beside a good one)*
7. A full run against a fixture tree leaves that tree byte-identical: every file's hash and the file set
   are unchanged before/after. *(evidence: V2 test hashing the tree — `BRIEF.md` §12.6)*
8. The kit path is never hardcoded: `--kit` is required, and a missing, non-existent or non-file `--kit`
   fails with a message naming the path and exit code `2`, without a traceback.
   *(evidence: V2 test on the error path)*
9. The spike's verdict is appended to `LOG.md` via `aiw log FOUNDATION-01 ...`, naming which of §10's
   outcomes (a) or (b) occurred, quoting the observed output, and stating that Phase 2 needs `--json` from
   the kit. *(evidence: the `LOG.md` row; human V4)*

## Out of scope

- Any GUI, web page, TUI, colour, or interactivity. Phase 0 is a table on stdout (§8).
- Any write to any file under this repo or any other — in particular `.agentic/**` (criterion 7, §12.6).
- `aiw board`, and adding `--json` to the kit. That is a separate `type: contract` task in the kit (§5,
  §11.2, decided 2026-10-19).
- Approve / block / close buttons, and `close`/`done` as an action at all (§11.5, decided 2026-10-19).
- Rendering SPEC criteria, `LOG.md` history, run-log tails, `files:` scope, `CONTEXT.md`, `ROADMAP.md` or
  `DECISIONS.md` — that is §8 Phase 2.
- A "Waiting on me" inbox across projects. The spike's `waiting on` column is the raw material for it,
  not the view.
- Filtering `.agentic/**` out of scope checks (§9.1). There is no scope view here, so there is nothing to
  filter; the rule becomes load-bearing at Phase 2.
- Persisting verifier findings to `REVIEW.md` (§11.4 — a kit/workflow change, raised separately).
- Fixing the profile caveat, or replacing the `desktop-python` profile's SmartPhotoAlbum-specific
  `contract` paths and `acceptance` list (§7 — machine dependency accepted, recorded in `DECISIONS.md`).
- Cleaning up the kit's template text still present in `PROJECT_RULES.md`, `ROADMAP.md` and `DECISIONS.md`
  (decided 2026-10-19: its own docs task, next).

## Files expected

- `pyproject.toml` (new) — project metadata, and the config that makes V0/V1/V2 resolve `src/`:
  `[tool.ruff]` (target `src`, `tests`), `[tool.mypy]` with `mypy_path = "src"`,
  `[tool.pytest.ini_options]` with `pythonpath = ["src"]`. Declares **no runtime dependency**.
- `src/projectboard/__init__.py` (new) — empty package marker.
- `src/projectboard/spike.py` (new) — the whole spike.
- `tests/test_spike.py` (new) — criteria 1–8. Fixture trees are built in `tmp_path` at run time; no
  fixture data is committed (D5, T2).
- `.agentic/tasks/FOUNDATION-01/LOG.md` — appended **only** with `aiw log`, never hand-edited. Not part of
  the diff.

`CONTEXT.md`, `HANDOFF.md` and `.agentic/runs/**` are written by `aiw` itself and are not files this task
edits.

## Verification

- **V0** `python -m ruff check . && python -m ruff format --check .`
- **V1** `python -m mypy src`
- **V2** `python -m pytest -q` — criteria 1, 2, 3, 4, 5, 6, 7, 8
- **V3** none (`v3: null` in the profile)
- **V4 (human)** — the spike's real acceptance, and it is not a code check:
  1. `aiw verify FOUNDATION-01` and confirm V0–V2 green, with the run log path recorded.
  2. Run the spike against the real root, e.g.
     `python -m projectboard.spike --root "C:\Users\PC\Documents\ARCA9_Projects" --kit "C:\Users\PC\Desktop\Agentic Workflow Kit\tools\aiw.py"`
  3. Read the table. Confirm `FOUNDATION-01` itself appears as `draft`/`specced` and that
     `SmartPhotoAlbum`'s `FOUNDATION-01` (`in_review`) reads `human`, not `agent`.
  4. Answer §10 honestly: (a) ~80% — no GUI needed, or (b) I wanted to click.
  5. Record it: `aiw log FOUNDATION-01 "<verdict>" --actor human --evidence "<the observed table or the run>"`.
  6. Then delete the spike (§8: "Delete it after"), or promote what was learned into a fresh SPEC.

Steps 2–4 are the reason this task exists. If they are skipped, the task has no acceptance evidence
whatever the pipeline says.

## Risks / unknowns

- **Importing private kit functions is fragile by design.** If the kit renames `_derive_next_action` or
  `load_yaml`, the spike breaks loudly (criterion 8's error path) rather than silently — which is the
  desirable failure. This fragility is the argument for §5's `--json` task, and the LOG verdict must say so.
- **The kit's `load_yaml` is hand-rolled** ("Zero third-party dependencies", `aiw.py` header). The spike
  must depend on it only for `id`, `status`, `title`, `kind`, `domain`, `tier`. It must not read `files:`
  or `candidates:` lists, whose parsing edges are untested. If a real `TASK.yaml` fails to parse, criterion
  6's warning path is the correct behaviour — a data wart surfaced, not hidden.
- **V0/V1 depend on ambient tool versions**, not a lockfile (ruff 0.17.1, mypy 2.4.0, pytest 9.1.1 were
  present when this SPEC was written). A future ruff release may add rules and turn V0 red for reasons
  unrelated to this code. Pinning is Phase 2's problem; a throwaway spike is not worth a lockfile.
- **`BRIEF.md`'s kit spike rule says output goes to `LOG.md`, never the source tree** (kit
  `docs/04_Scenario_Briefs.md` C8). This SPEC deviates: it puts the spike under `src/` and tests under
  `tests/`. Reason: the pipeline can only verify what is under the profile's `paths.source`, and rule 7 —
  "a claim of success without a run log or a test is not evidence" — outranks a convention that would
  leave the spike unverifiable. Recorded as a decision (2026-10-19). The code is still thrown away.
- **The spike must not be promoted by accident.** Its "80%" answer would tempt someone to keep it and grow
  a board out of it. §8 Phase 0 forbids that; criterion 9's verdict plus deletion is the mitigation.
- **PySide6 is not installed.** If the verdict is (b), the stack may be PySide6, which becomes a new
  dependency needing its own decision and install (P1) before any Phase 2 code exists.
- **The profile's `acceptance` list is SmartPhotoAlbum's** (synthetic test photos, thumbnails). The V4 steps
  above are therefore written into this SPEC rather than read from the profile. The profile's list is not
  edited — §7 caveat, accepted.
- **A root with many sibling projects may surface `.agentic` trees the human forgot about**, including this
  repo. That is the spike working, not a defect.
- **`waiting_on` for `draft` is a judgement**: `BRIEF.md` §12.3 omits `draft` from the "waiting on me"
  inbox, while a `draft` task really is blocked on a human writing a SPEC. The spike shows `human` and lets
  the real inbox decide at Phase 2. Flagged, not resolved.

## Open questions

None. All `BRIEF.md` §11 questions were resolved with the human on 2026-10-19 and recorded in
`DECISIONS.md`; §11.6 (`AGENTS.md` / `PROJECT_RULES.md`: this project's own, not the kit's) is already
settled by `aiw setup` having created them.

## 5b. Files this task may touch (scope guard)

- `pyproject.toml`
- `src/projectboard/__init__.py`
- `src/projectboard/spike.py`
- `tests/test_spike.py`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`

## 6. Previous handoff (resuming)

# HANDOFF: FOUNDATION-01

**Task:** ProjectBoard Phase 0 spike: throwaway terminal table of aiw task state across projects
**Status:** in_review  |  tier T1  |  type normal  |  verify cycles 4

## Done since last session
- status specced -> approved (2026-10-20T00:22:25)
- route -> T1 (2026-10-20T00:23:16)
- verify green (2026-10-20T00:34:15)
- verify green (2026-10-20T00:48:08)
- verify green (2026-10-20T00:53:15)
- verify green (2026-10-20T00:58:54)

## Verified
last run: `FOUNDATION-01-20261020-005853.log` (see tail in CONTEXT.md)

## Changed files
- `.agentic/`
- `.opencode/`
- `AGENTS.md`
- `BRIEF.md`
- `DECISIONS.md`
- `PROJECT_RULES.md`
- `ROADMAP.md`
- `docs/`
- `pyproject.toml`
- `src/`
- `tests/`

## Next single action
Review the diff, do the V4 manual step, then aiw close FOUNDATION-01

## Open questions
- (none)

## Exact resume commands
```
aiw show FOUNDATION-01
aiw ctx FOUNDATION-01
aiw next
```

## Dead ends / do not retry
- (none recorded)

> (44 lines - trim this. A handoff is a reload, not a summary.)

## 7. Last verification output (tail)

```
(from FOUNDATION-01-20261020-005853.log)
# verify FOUNDATION-01 @ 2026-10-20T00:58:53
# tiers: v0, v1, v2
# changes: .agentic/, .opencode/, AGENTS.md, BRIEF.md, DECISIONS.md, PROJECT_RULES.md, ROADMAP.md, docs/, pyproject.toml, src/, tests/


===== v0 (format / lint) exit=0 =====
$ python -m ruff check . && python -m ruff format --check .
All checks passed!
13 files already formatted

===== v1 (build / typecheck) exit=0 =====
$ python -m mypy src
Success: no issues found in 2 source files

===== v2 (unit tests) exit=0 =====
$ python -m pytest -q
.....................                                                    [100%]
21 passed in 0.46s
```
