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
