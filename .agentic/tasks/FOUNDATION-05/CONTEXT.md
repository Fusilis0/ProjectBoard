# CONTEXT: FOUNDATION-05 - Detail pane loads off the GUI thread with a refresh-scoped cache so selecting a task never freezes

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: FOUNDATION-05
kind: task
title: Detail pane loads off the GUI thread with a refresh-scoped cache so selecting a task never freezes
domain: foundation
status: in_review
type: normal
stack: desktop-python
schema_version: 2
files:
  - src/projectboard/model.py
  - src/projectboard/app.py
  - tests/test_model.py
  - tests/test_app_smoke.py
candidates: []
contract_files: []
architecture_change: false
cross_domain: false
api_change: false
confidence: 0.65
related_task: null
attempt_count: 0
verify_cycles: 4
tier: T1
model: null
escalation_history: []
created: "2026-10-21T14:41:04"
updated: "2026-10-22T03:09:56"
quota_cost: 0
spec_hash: 422896d0cff9d5ed
artifact: user_visible
artifact_files:
  src/projectboard/model.py: infra
  src/projectboard/app.py: infra
  tests/test_model.py: test
  tests/test_app_smoke.py: test
artifact_source: "files:"
gates:
  spec_approval: human
  post_build: human
  v4: human
  close: human
gate_reason: "artifact=user_visible: only a human can see the rendered result (raised by SPEC: Artifact: user-visible)"
gate_origin: approval
gates_frozen_at: "2026-10-21T16:37:17"
spec_hash_at_approval: 422896d0cff9d5ed
approved_at: "2026-10-21T16:37:17"
previous_status: in_review
last_run:
  path: .agentic/runs/FOUNDATION-05-20261022-030953.log
  result: green
  full: true
  tiers:
    v0: PASS
    v1: PASS
    v2: PASS
  at: "2026-10-22T03:09:56"
verifier_verdict:

scope_base:
  at: "2026-10-21T22:47:52"
  dirty:
    - .opencode/opencode.jsonc
    - AGENTS.md
    - BRIEF.md
    - DECISIONS.md
    - PROJECT_RULES.md
    - ROADMAP.md
    - docs/design/README.md
    - docs/domains/README.md
    - docs/domains/foundation.md
    - pyproject.toml
    - src/projectboard/__init__.py
    - src/projectboard/__main__.py
    - src/projectboard/__pycache__/__init__.cpython-311.pyc
    - src/projectboard/__pycache__/__main__.cpython-311.pyc
    - src/projectboard/__pycache__/app.cpython-311.pyc
    - src/projectboard/__pycache__/model.cpython-311.pyc
    - src/projectboard/__pycache__/spike.cpython-311.pyc
    - src/projectboard/app.py
    - src/projectboard/model.py
    - tests/__pycache__/test_app_smoke.cpython-311-pytest-9.1.1.pyc
    - tests/__pycache__/test_model.cpython-311-pytest-9.1.1.pyc
    - tests/__pycache__/test_spike.cpython-311-pytest-9.1.1.pyc
    - tests/test_app_smoke.py
    - tests/test_model.py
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

8 of 13 entries (matched on domain/files, newest if no match)

## 2026-10-21 — v5: the board observes; it never runs a workflow action

**Status:** accepted — supersedes "Actions run through `aiw`, in a separate layer, with the gates intact" and, through it, the 2026-10-19 read-only entry.

**Alternatives considered:**
- **Keep the action layer (Verify / Accept / Close buttons)** — it was the 2026-10-21 decision, and it removes terminal typing. Rejected: v5 moves every command to the agent. Buttons would make the human the operator again, preserve the gate ceremony the human asked to delete, and let a click stand in for a human decision.
- **Read-only observation, with the "ask" surfaced** (chosen) — the board shows what each chat is doing and what, if anything, the human must look at or decide. The human still says "looks good" in chat. Zero write surface, zero new failure modes.
- **Remove the board** — rejected: cross-project visibility is still the reason it exists.

**Decision:** ProjectBoard has no verify, accept, close, approve, or block control. It reads the kit's `--json`, renders state, and displays the one thing the human must look at or decide. It never writes any project's state.

**Rationale:** the human's job is intent, judgement, visual acceptance and the irreversible. A button that performs `aiw accept` is either a rubber stamp (if it does not capture a real look) or a terminal in disguise. The v5 workflow already records the human's words from chat; the board's value is knowing *where to look*, not *what to press*.

**Consequences:** `FOUNDATION-06`, `-07`, `-08` (Verify / Accept / Close actions) are abandoned. The read model and banner must stop rendering command syntax and instead expose the v5 state: which chat holds the task, and what is waiting on the human (`BOARD-V5`). The kit's `next_action` is now agent-facing, so the board must not show it verbatim.

**Generated tasks:** `BOARD-V5` (adapt the read model and UI to v5), plus the open verifier finding on `FOUNDATION-05`.

---

## 2026-10-21 — Actions run through `aiw`, in a separate layer, with the gates intact

**Status:** superseded by 2026-10-21 - v5: the board observes; it never runs a workflow action

**Alternatives considered:**
- **Stay read-only and keep showing the command** — zero risk, and the status quo the 2026-10-19 entry chose. Costs the human leaving the window for every verify/accept/close, which is exactly what they asked to stop doing.
- **Hand off to a terminal with the command pre-filled** — no write path of our own, but it is not "close the loop from the board"; it is the same context switch with extra steps.
- **The view calls the mutating subcommands directly** — least new code, but it puts command construction and process handling in the widget layer, breaks A2/A3, and makes the write path untestable outside Qt.
- **A separate actions layer that shells out to `aiw`, plus confirmation UI that preserves each gate** — chosen. One module owns argv, cwd, timeouts and output; the view only renders and confirms; `aiw` remains the only writer.
- **Edit `TASK.yaml`/`LOG.md`/`transitions.jsonl` directly** — fastest and completely wrong: it bypasses every kit precondition, the evidence chain and the schema the kit owns.

**Decision:** The board gains exactly three actions — **verify**, **accept**, **close** — each executed as `aiw <subcommand>` with `cwd=<project>`, argv only, `stdin=DEVNULL`, no shell, and the result reported from a re-read of `aiw show --json`, never from parsed human-formatted output or from the exit code alone. No other mutating subcommand is reachable (`status`, `sync`, `advance`, `handoff`, `log`, `decision`, `new`, `route`, `ctx`, `verdict` are out). Gate semantics are preserved per command:

| Action | What it is | What the board must not imply | Confirmation |
|---|---|---|---|
| `verify` | evidence: runs V0–V3, writes a run log, may move status | that it accepts the work or replaces the verifier's verdict | dialog naming project/status + a non-default `Run verify` |
| `accept` | the human's V4 record (`--note`, ≥8 chars, human-written) | that it closes anything | dialog with an empty note field; confirm disabled below 8 chars; no prefill, no template |
| `close` | acceptance | that the board decided | DoD checklist from `show --json` + typing the exact task ID; `Close task` disabled until it matches |

`aiw close` is invoked with `--yes` **only** after the typed-ID match, because the kit's `input("Close <ID>? [y/N]")` cannot be answered from a GUI: with stdin inherited it waits invisibly, with stdin at EOF it declines. The typed ID is stricter than `[y/N]`; `--yes` skips the prompt, not the kit's checks. `aiw advance` is never run by the board: an auto-gate task is not the human's to close, and the board shows the command instead.

**Rationale:** The human asked for the loop to close in one window. Keeping `aiw` as the only writer preserves every precondition and every attribution (`transitions.jsonl` records `human` / `aiw`), so the board adds a front end, not a second authority. A separate layer is what makes that verifiable: `actions.py` is Qt-free and unit-testable, the view cannot build a command, and the read model is untouched. Doing it as one layer plus one command per task means each gate is designed and reviewed on its own instead of arriving as a bundle of buttons.

**Consequences:** The domain invariant "read-only" is **narrowed, not deleted**: the board is read-only as a *view* — it never writes project state itself and never parses `TASK.yaml` — and it mutates only by invoking `aiw` after an explicit human confirmation. `docs/domains/foundation.md` still says "read-only; today there is none", so it needs an update; that file is outside S1's `src/**`+`tests/**` and is owed to a Scribe/human pass, not to these builds. S3 applies to the *design*: which commands exist, what they may do and what the confirmations say are decided here and approved by the human; the builder implements the SPEC and decides nothing. Irreversibility is real — a close cannot be undone from the board, a verify burns a `verify_cycles` slot, and three failed cycles make the kit set `needs_design`. Long-running verify has no cancel in v1 (killing it would leave a half-written run log), so the board refuses to close its window while an action is in flight. The risk this decision accepts is the stray click on `close`; the mitigations are structural (accept must already be recorded, the exact ID must be typed, `Cancel` is the default, no shortcut, one action at a time) and the kit re-checks everything.

**Generated tasks:** `FOUNDATION-06` (action layer + Verify), `FOUNDATION-07` (Accept), `FOUNDATION-08` (Close).

## 2026-10-21 — Detail loading: off the GUI thread plus a refresh-scoped cache

**Status:** accepted

**Alternatives considered:**
- **Cache only, stay synchronous** — removes the repeat cost for a task already read, but the first click on each task still blocks for a subprocess; the human's multi-second report would remain unexplained.
- **Async only, no cache** — no freeze, but every reselect re-runs `aiw show` and the pane flickers through a loading state on a task the human just looked at.
- **Preload detail for every task during `aiw list`** — N subprocesses per refresh (12 tasks × ~205 ms ≈ 2.5 s here) on a refresh that is already synchronous; strictly worse than the problem.
- **Off the GUI thread + a cache invalidated by `Refresh`** — chosen.
- **Extend the kit's `list --json` to carry detail fields** — would remove the second call entirely, but it is a contract change in a human-owned shared file and a different project's task; not needed to fix the freeze.

**Decision:** `Board.detail(task)` is memoized per `(project, task id)` and invalidated only by `Board.refresh()`; the window loads it on a worker (`QThreadPool`) and paints the banner from the in-memory row first. Every detail request carries a token and is applied only if it still matches the current selection and the current refresh generation; late results are dropped silently. Budget: banner ≤ 50 ms p95 (structurally zero subprocess work first), cache-hit detail ≤ 50 ms, cache-miss detail ≤ 600 ms p95 with visible loading text, and no GUI-thread block over 50 ms from a selection.

**Rationale:** Measured in this tree, in the app, on this machine (2026-10-21): `MainWindow._show_task` = 202–215 ms, `_detail_text` = 0.01 ms, `Board.detail` = 200–225 ms over 20 samples, `Board.refresh` = 407–425 ms for 2 projects, bare Python startup = 55 ms, `cmd /c aiw` = 205 ms vs 145 ms direct. The kit subprocess is the whole cost, so removing it from the GUI thread fixes the class of problem; caching removes the repeated cost; async without cache would still re-fetch on every reselect.

**Consequences:** `Board`'s public surface is unchanged — same signatures, same types, no new public member — so A1 is not triggered and `FOUNDATION-05` is not `type: contract`; the semantic change (a memo invalidated by the only re-read the window has) is recorded here instead, and it is visible to the human as "Refresh is how you see outside changes". Failed details are not cached, so a transient kit failure retries. No timer, watcher or poller is introduced; refresh stays synchronous. The reported multi-second freeze was **not** reproduced (20 samples, 200–225 ms); V4 must arbitrate with a stopwatch and a deliberately slow stub kit. If it is still large after this, the remaining suspects are the synchronous refresh and the `cmd /c` shim, each needing its own task and number — not a widening of this one.

**Generated tasks:** `FOUNDATION-05`.

## 2026-10-21 — Stack for the board: PySide6 desktop

**Status:** accepted

**Alternatives considered:**
- **PySide6 desktop** — reuses the existing `desktop-python` profile, gives a real window, a project selector and a native folder picker, and matches the UI SmartPhotoAlbum will eventually need; costs a large runtime dependency and packaging before anyone else runs it.
- **Local stdlib web page** (`http.server` + one HTML file) — least code and JSON is natural, but costs a local server, a browser tab instead of an app, and a folder picker the browser will not give; rejected.
- **`aiw board` terminal subcommand** — lives where the data lives and needs no packaging, but it is not a GUI and the Phase 0 verdict already rejected the terminal form on use; rejected.
- **Decide later** — the Phase 0 verdict exists precisely to end this deferral; deferring again blocks Phase 2 for no new evidence; rejected.

**Decision:** The board is a **PySide6 desktop application**, one window, read-only, launched as `python -m projectboard --root <ROOT>`. PySide6 is pinned to `6.12.0`, the version installed and tested at build time.

**Rationale:** The Phase 0 verdict said the human wants to click, not read a table. PySide6 is the only option that gives a real window and a native picker without inventing a server, and it is the stack this project's profile already assumes; the web page would have been cheaper today and a second thing to maintain tomorrow.

**Consequences:** PySide6 becomes the project's only runtime dependency (P1, P3), so a fresh clone must install it and packaging/installer work is owed before anyone else runs the board. The view stays thin — grouping, ordering and `next_action` live in the read model or the kit (A2, A3) — and the window is tested offscreen, so V2 needs no display. The decision does not add a write path: the board still never calls `aiw status`, `accept` or `close`. *(Partly superseded 2026-10-21: the board now calls `verify`, `accept` and `close` through the action layer — see "Actions run through `aiw`, in a separate layer, with the gates intact"; `status` remains unreachable.)*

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

## 4. SPEC

# SPEC: FOUNDATION-05 - Detail pane loads off the GUI thread with a refresh-scoped cache so selecting a task never freezes

> Owner: architect. Build starts only after `/approve FOUNDATION-05`.
> Decisions: `DECISIONS.md` 2026-10-21 "Detail loading: off the GUI thread plus a refresh-scoped cache".

## Goal

Selecting a task must never block the window. Measured in this tree (2026-10-21, this machine,
2 projects / 12 tasks): `MainWindow._show_task` costs 202–215 ms, of which the detail text costs
0.01 ms and `Board.detail` (one `aiw show --json` subprocess) costs the rest. The human reports
multi-second freezes that this measurement does not reproduce, so the fix must remove the blocking
structurally and leave a number to check afterwards — not tune a number.

Selection paints the banner from the row already in memory. The detail pane fills from a background
load, and the same task is never fetched twice between two `Refresh` clicks.

## Contract

- `Board.detail(task) -> dict[str, Any]` keeps its signature and its meaning: the kit's
  `aiw show <ID> --json` task object, `{}` when the kit cannot answer. It gains one documented
  behaviour: results are **memoized per `(project, task id)` until `Board.refresh()`**, which is the only
  invalidation point. Failures (`{}`) are never memoized.
- `Board`'s public surface does not change: no new public method, attribute, type or signature. The
  memo is private. A1 is therefore **not** triggered and this task is not `type: contract`; the
  behaviour change is recorded in `DECISIONS.md` instead.
- The read model stays the only thing that runs `aiw` (A2): every `aiw show` call is still
  `model.load_detail`, reached through `Board.detail`. `app.py` never builds a command and never
  spawns a process; it only schedules `board.detail(task)` on a worker.
- `MainWindow._show_task(task)` order is fixed: set `_current_action` and the banner, set the detail
  pane to the loading text, *then* request the detail. No subprocess may start before the banner text
  is set. The two fixed strings are `loading detail…` (while a request is outstanding) and
  `detail unavailable — Refresh to retry` (the kit returned `{}`).
- Every detail request carries a token (monotonic per window) and is applied only when the token is
  still current **and** `(task.project, task.id)` is still the selected row. A result that fails
  either check is dropped silently — it may never overwrite the banner or the pane.
- `Board.refresh()` is still synchronous and unchanged; it invalidates the memo, so the restored
  selection re-reads exactly once.
- No `QTimer`, no `startTimer`, no polling loop, no file watcher: detail is requested only on
  selection, on selection restore and on refresh-restore.

## Latency budget (the number the task is judged by)

- Selection → banner/tree repaint: **≤ 50 ms p95**, and structurally zero subprocess work first.
- Selection → detail text, cache hit: **≤ 50 ms p95**.
- Selection → detail text, cache miss (warm kit): **≤ 600 ms p95**, with visible loading text in
  between. Measured baseline today: 205 ms per `aiw show` on this machine.
- The GUI thread is never blocked by a selection for more than **50 ms**.

## Acceptance criteria

1. `Board.detail(task)` runs the kit **once** for two calls with no intervening `refresh()`
   (counting fake `aiw` in `tests/test_model.py`).
2. `Board.refresh()` clears the memo: after a refresh the next `detail()` call runs the kit again.
3. A failed detail (`{}` — non-zero exit, bad JSON or timeout) is not memoized: the next call retries.
4. Selecting a task sets the banner and clears the pane to the loading text **before** any detail
   call is made. Test: a fake board whose `detail` records, at the moment it is entered, both
   `window.banner.text()` and `window.detail.text()`, then blocks on a `threading.Event`. Those two
   recorded values must be the new task's banner and the loading text — that is the ordering proof.
   Release the event and spin `processEvents()` until the pane leaves the loading state, bounded by
   a fixed iteration count (no sleep, no wall-clock assertion — T2); then `detail_calls == 1`.
5. The detail call executes on a thread other than the GUI thread: the fake records
   `threading.get_ident()` and the test asserts it differs from the main thread's ident.
6. Out-of-order results cannot lie: with a fake board whose calls are released in reverse order
   (select A, select B, release B, release A), the banner and the pane always describe the most
   recently selected task; the late A result is discarded.
7. A refresh during a pending detail load discards the pending result: a result requested before
   the refresh is never shown after the re-render (fake board, same event mechanism).
8. Re-selecting the same task after its detail is cached shows the detail immediately and adds no
   kit call (`detail_calls` stays 1); after `Refresh` it adds exactly one.
9. When the kit cannot answer, the pane shows a text containing `detail unavailable` and the banner
   still shows the kit's `next_action` verbatim; no exception escapes the window.
10. `MainWindow` still closes without an exception when a detail load is in flight (job result for a
    destroyed window is ignored).
11. Existing behaviour is preserved: `Copy` copies `next_action`; `in_review` keeps
    `HUMAN_LABEL`; clearing the selection shows `Select a task`; all FOUNDATION-03/04 tests stay
    green with no weakening.
12. V0, V1 and V2 green with a run log in `.agentic/runs/`.

## Out of scope

- Making `Board.refresh()` / `aiw list` asynchronous — refresh stays synchronous (measured 407–425
  ms for this root). If V4 still shows a freeze, that is a new task, not a silent widening of this
  one.
- Changing `aiw_command()` or shortcutting the `cmd /c aiw` shim (measured 205 ms via the shim vs
  145 ms direct; a separate concern with its own Windows-portability risk).
- Preloading detail for every task during refresh (N subprocesses per refresh) or extending the
  kit's `list --json` payload (a kit change, human-owned).
- Any write surface, any new button, any change to the detail pane's layout or fields.
- Rendering run-log tails or SPEC text.

## Files expected

- src/projectboard/model.py
- src/projectboard/app.py
- tests/test_model.py
- tests/test_app_smoke.py

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
  <!-- The freeze is felt, not asserted: V4 is required and can only be performed by the human. -->
- Manual (V4):
  1. `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects` and open the board.
  2. In the **Project** tab, click five different tasks, then back and forth between two of them.
     The banner and the selected row change on the click; the pane shows `loading detail…` and then
     fills. Re-clicking a task whose detail is already shown is instant.
  3. With a stopwatch, time click → detail text five times on previously unselected tasks; record
     the median in the task's `LOG.md`. It must be ≤ 600 ms; any freeze longer than ~1 s is a fail
     and the task goes back to the architect.
  4. Simulate a slow kit: create `<TEMP>\slow-kit\tools\aiw.py` like this —
     `import json, sys, time; time.sleep(3); print(json.dumps({"task": {"files": ["STUB-" + sys.argv[2]]}}))`
     — set `AIW_KIT=<TEMP>\slow-kit` and relaunch. Click A, then B, then C quickly. The banner
     repaints on every click, the pane shows the loading text, and when the results land the pane
     shows only **C**'s stub — never A's or B's. No freeze, no crash.
  5. Click **Refresh** after changing a task's status in another terminal (`aiw status ...`): the
     restored selection shows the new status and re-reads the detail once (no stale `last run`).
  6. Hash every `.agentic` tree under the root before and after the session; the hashes match.

## Risks / unknowns

- The reported multi-second freeze was **not** reproduced here (205–225 ms per detail call, 20
  samples). The most likely causes are a cold first spawn, machine load, or a root with more
  projects than the two measured. V4 step 3 is the arbitration: if the number is still large, the
  remaining suspects are the synchronous refresh and the `cmd /c` shim, each with its own task.
- Qt's `QThreadPool` waits for running jobs at exit. A hung `aiw show` is bounded by
  `load_detail`'s 20 s timeout, so closing the window can delay exit by up to that bound.
- `tests/test_app_smoke.py`'s `FakeBoard.detail` is synchronous. The new tests need a fake that can
  block and record thread identity; do not introduce `sleep`/`QTest.qWait` with a real duration. Use
  a `threading.Event` for the worker hand-off and a bounded `processEvents()` spin to drain the
  queued result (a fixed iteration cap, never a wall-clock assertion).
- Memoizing makes `detail()` a snapshot: kit changes made outside the board are visible only after
  `Refresh`. That is the documented contract and matches FOUNDATION-04.

## Open questions

- None for the build. (Open for the human: whether a still-large V4 number is worth a follow-up
  asynchronous-refresh task; not part of this SPEC.)

## 5b. Files this task may touch (scope guard)

- `src/projectboard/model.py`
- `src/projectboard/app.py`
- `tests/test_model.py`
- `tests/test_app_smoke.py`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`

## 7. Last verification output (tail)

```
(from FOUNDATION-05-20261022-030953.log)
# verify FOUNDATION-05 @ 2026-10-22T03:09:53
# tiers: v0, v1, v2
# changes: .agentic/config.yaml, .agentic/quota.log, .agentic/runs/FOUNDATION-01-20261020-003413.log, .agentic/runs/FOUNDATION-01-20261020-004806.log, .agentic/runs/FOUNDATION-01-20261020-005314.log, .agentic/runs/FOUNDATION-01-20261020-005853.log, .agentic/runs/FOUNDATION-01-20261020-151543.log, .agentic/runs/FOUNDATION-01-20261020-153709.log, .agentic/runs/FOUNDATION-01-20261020-154225.log, .agentic/runs/FOUNDATION-01-20261020-154607.log, .agentic/runs/FOUNDATION-01-20261020-155706.log, .agentic/runs/FOUNDATION-02-20261020-220140.log, .agentic/runs/FOUNDATION-02-20261020-221121.log, .agentic/runs/FOUNDATION-02-20261021-000120.log, .agentic/runs/FOUNDATION-02-20261021-000655.log, .agentic/runs/FOUNDATION-02-20261021-000734.log, .agentic/runs/FOUNDATION-03-20261021-004541.log, .agentic/runs/FOUNDATION-03-20261021-004643.log, .agentic/runs/FOUNDATION-03-20261021-004705.log, .agentic/runs/FOUNDATION-03-20261021-005534.log, .agentic/runs/FOUNDATION-03-20261021-010557.log, .agentic/runs/FOUNDATION-03-20261021-010628.log, .agentic/runs/FOUNDATION-04-20261021-141801.log, .agentic/runs/FOUNDATION-05-20261021-164651.log, .agentic/runs/FOUNDATION-05-20261021-164939.log, .agentic/runs/FOUNDATION-05-20261022-030715.log, .agentic/sessions/designer.md, .agentic/sessions/transfer.md, .agentic/sessions/worker.md, .agentic/setup-brief.md, .agentic/tasks/FOUNDATION-01/CONTEXT.md, .agentic/tasks/FOUNDATION-01/EVIDENCE.md, .agentic/tasks/FOUNDATION-01/HANDOFF.md, .agentic/tasks/FOUNDATION-01/LOG.md, .agentic/tasks/FOUNDATION-01/SPEC.md, .agentic/tasks/FOUNDATION-01/TASK.yaml, .agentic/tasks/FOUNDATION-01/transitions.jsonl, .agentic/tasks/FOUNDATION-02/CONTEXT.md, .agentic/tasks/FOUNDATION-02/EVIDENCE.md, .agentic/tasks/FOUNDATION-02/HANDOFF.md, .agentic/tasks/FOUNDATION-02/LOG.md, .agentic/tasks/FOUNDATION-02/SPEC.md, .agentic/tasks/FOUNDATION-02/TASK.yaml, .agentic/tasks/FOUNDATION-02/transitions.jsonl, .agentic/tasks/FOUNDATION-03/CONTEXT.md, .agentic/tasks/FOUNDATION-03/EVIDENCE.md, .agentic/tasks/FOUNDATION-03/LOG.md, .agentic/tasks/FOUNDATION-03/SPEC.md, .agentic/tasks/FOUNDATION-03/TASK.yaml, .agentic/tasks/FOUNDATION-03/transitions.jsonl, .agentic/tasks/FOUNDATION-04/CONTEXT.md, .agentic/tasks/FOUNDATION-04/EVIDENCE.md, .agentic/tasks/FOUNDATION-04/LOG.md, .agentic/tasks/FOUNDATION-04/SPEC.md, .agentic/tasks/FOUNDATION-04/TASK.yaml, .agentic/tasks/FOUNDATION-04/transitions.jsonl, .agentic/tasks/FOUNDATION-05/CONTEXT.md, .agentic/tasks/FOUNDATION-05/EVIDENCE.md, .agentic/tasks/FOUNDATION-05/LOG.md, .agentic/tasks/FOUNDATION-05/SPEC.md, .agentic/tasks/FOUNDATION-05/TASK.yaml, .agentic/tasks/FOUNDATION-05/transitions.jsonl, .agentic/tasks/FOUNDATION-06/CONTEXT.md, .agentic/tasks/FOUNDATION-06/EVIDENCE.md, .agentic/tasks/FOUNDATION-06/LOG.md, .agentic/tasks/FOUNDATION-06/SPEC.md, .agentic/tasks/FOUNDATION-06/TASK.yaml, .agentic/tasks/FOUNDATION-06/transitions.jsonl, .agentic/tasks/FOUNDATION-07/CONTEXT.md, .agentic/tasks/FOUNDATION-07/EVIDENCE.md, .agentic/tasks/FOUNDATION-07/LOG.md, .agentic/tasks/FOUNDATION-07/SPEC.md, .agentic/tasks/FOUNDATION-07/TASK.yaml, .agentic/tasks/FOUNDATION-07/transitions.jsonl, .agentic/tasks/FOUNDATION-08/CONTEXT.md, .agentic/tasks/FOUNDATION-08/EVIDENCE.md, .agentic/tasks/FOUNDATION-08/LOG.md, .agentic/tasks/FOUNDATION-08/SPEC.md, .agentic/tasks/FOUNDATION-08/TASK.yaml, .agentic/tasks/FOUNDATION-08/transitions.jsonl, src/projectboard/app.py, src/projectboard/model.py, tests/test_app_smoke.py, tests/test_model.py


===== v0 (format / lint) exit=0 =====
$ python -m ruff check . && python -m ruff format --check .
All checks passed!
52 files already formatted

===== v1 (build / typecheck) exit=0 =====
$ python -m mypy src
Success: no issues found in 4 source files

===== v2 (unit tests) exit=0 =====
$ python -m pytest -q
...............................                                          [100%]
31 passed in 1.85s
```
