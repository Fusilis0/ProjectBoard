# CONTEXT: FOUNDATION-06 - Action layer plus Verify: run aiw verify from the board behind an explicit confirmation

> Assembled by `aiw ctx`. This file *replaces* re-explaining the project. Attach or paste it,
> then work. If something needed for this task is missing here, fix the source file (`PROJECT_RULES.md`, a domain doc, `DECISIONS.md`) rather than explaining it in chat.

## 0. Task state (machine-readable, from TASK.yaml)
```yaml
id: FOUNDATION-06
kind: task
title: "Action layer plus Verify: run aiw verify from the board behind an explicit confirmation"
domain: foundation
status: draft
type: contract
stack: desktop-python
schema_version: 2
files:
  - src/projectboard/actions.py
  - src/projectboard/dialogs.py
  - src/projectboard/app.py
  - tests/test_actions.py
  - tests/test_dialogs.py
  - tests/test_app_actions.py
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
created: "2026-10-21T14:41:07"
updated: "2026-10-21T14:43:43"
quota_cost: 0
spec_hash: f44ef1c165c3465b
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

**Status:** accepted — supersedes 2026-10-19 "No write surface in v1: the board shows the human's next step, and does not perform it"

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

# SPEC: FOUNDATION-06 - Action layer plus Verify: run aiw verify from the board behind an explicit confirmation

> Owner: architect. Build starts only after `/approve FOUNDATION-06`.
> Decisions: `DECISIONS.md` 2026-10-21 "Actions run through aiw, in a separate layer, with the gates
> intact" (supersedes the 2026-10-19 no-write-surface entry).
> This is the first write path. `type: contract` is deliberate: it is the interface every later
> action reuses, and it reverses a stated domain invariant. Read-model types are **unchanged** (A1
> is not mechanically triggered; the human gate is).

## Goal

The human wants to close the loop without leaving the board. This task adds the **action layer** and
exactly one action: **Verify**. Nothing else mutates.

`aiw verify` is not a human gate; it is evidence. It runs the project's pipeline, writes a run log
and lets the kit move the task's status (`in_review` on green, `in_progress` / `needs_design` on
failure). The board must say that before running it, must not present the result as acceptance, and
must report the outcome **from a re-read of `aiw show --json`**, never from the exit code or from
parsed human-formatted output.

## Contract

### `src/projectboard/actions.py` (new, Qt-free, the only writer)

```python
DEFAULT_ACTION_TIMEOUT = 20.0     # accept/close; verify passes timeout=None
OUTPUT_LIMIT = 64 * 1024          # last 64 KiB of combined output, marker line when cut

@dataclass(frozen=True)
class ActionResult:
    command: tuple[str, ...]      # what was executed, argv only
    returncode: int | None        # None when it did not run (timeout / OSError)
    timed_out: bool
    output: str                   # combined stdout + stderr (stdout first), bounded

@dataclass(frozen=True)
class ActionOutcome:
    action: str                   # "verify"
    result: ActionResult
    status_after: str             # task status after board.refresh(), "" if gone
    confirmed: bool               # the kit recorded evidence, see below
    summary: str                  # one plain sentence, generated here, not in the view

def verify_argv(project: Project, task_id: str) -> list[str]
def run_action(argv: Sequence[str], cwd: Path, timeout: float | None) -> ActionResult
def verify_task(board: Board, task: Task) -> ActionOutcome   # blocking; call off the GUI thread
```

- `verify_argv` is exactly `aiw_command() + ["verify", task_id]` — no `--tier` (always the full
  pipeline), no `--yes`, no other subcommand token. `task_id` comes from the read model, never from
  a text field.
- `run_action` uses `subprocess.run(argv, cwd=cwd, stdin=subprocess.DEVNULL,
  capture_output=True, text=True, timeout=timeout, check=False)`; never `shell=True`; env inherited
  unchanged; the board writes no file of its own and logs nothing to disk (D3).
- `verify_task` sequence: build argv → `run_action(..., timeout=None)` → `board.refresh()` →
  `board.detail(task)` → build `status_after`, `confirmed`, `summary`. `confirmed` is
  `bool(detail.get("last_run", {}).get("path"))` — the kit wrote a run log for this task.
  `summary` is one of:
  - `verify exited 0 · <ID> is now <status> · run <path> (<result>)`
  - `verify exited 0 · <ID> is now <status> · no run log recorded`
  - `verify exited <n> · the kit refused; see the output below`
  - `verify did not run · <reason>` (OSError / timeout)
- `actions.py` does not import PySide6, does not parse `TASK.yaml`, and exposes no other command.

### `src/projectboard/dialogs.py` (new, view-only widgets, no decisions)

`VerifyDialog(QDialog)` renders the exact text below and returns accepted/rejected. It does not run
anything. Public attributes for the tests: `body` (QLabel), `confirm` (QPushButton), `cancel`
(QPushButton).

- Title: `Run verify for <ID>?`
- Body (line breaks as shown):
  ```
  Project: <project>
  Task:    <ID> - <title>
  Status:  <status>

  This runs the project's verification pipeline in <project> once and lets aiw record the result.
  It writes a run log under .agentic/runs/ and may change the task's status.

  It does not accept the work, does not close the task, and does not replace the verifier's verdict.
  The board re-reads the task when the run finishes.
  ```
- Buttons: `Run verify` and `Cancel`. `Cancel` is the default button; `Run verify` is not the
  default and has no shortcut. Esc rejects.

### `src/projectboard/app.py`

- New `action_bar` under the banner row: `verify_button` ("Verify…"), `action_status` (QLabel),
  `action_output` (read-only `QPlainTextEdit`, hidden until the first action finishes).
- `verify_button` is enabled only when a task is selected and its status is `in_progress` or
  `verifying`. When disabled it carries a tooltip `the kit says: <next_action>` — the kit's string,
  verbatim (A3).
- Clicking it opens `VerifyDialog`; only `Accepted` starts the job.
- The job runs `actions.verify_task(board, task)` on `QThreadPool.globalInstance()` (never on the
  GUI thread). While it runs: `action_status` is `verify running for <ID>… (this can take minutes)`,
  `refresh_button` and all action buttons are disabled, and the window stays responsive.
- The job wrapper catches every exception: `action_status` becomes
  `action failed: <ExceptionType>: <message>`, the controls are re-enabled, and nothing is re-raised
  into the event loop (a failed job must never leave the window stuck in "running").
- On completion: re-render from the refreshed board (`_populate`, `_update_status`,
  `_restore_place`), set `action_status` to `outcome.summary`, fill `action_output` with
  `$ <command joined by single spaces>` then the last 25 lines of `outcome.output`, and re-enable
  the buttons from the new task status. No second `Board.refresh()` — the job already refreshed.
- `closeEvent` while an action is running: `event.ignore()`, `action_status` =
  `An action is running (<ID>, verify). The board will not kill a pipeline; wait for it to finish.`
- The status label keeps `read-only` for the view and adds the write path's scope:
  it must contain both `read-only` and `actions: aiw only`.
- Nothing else in the window may invoke a mutating command; `advance`, `status`, `sync`, `handoff`,
  `log`, `decision` and `close` are not reachable from this task.

## Acceptance criteria

1. `verify_argv` returns exactly `aiw_command() + ["verify", <id>]` for a project and task id
   (unit test), with no `--tier`, no `--yes` and no other subcommand.
2. `run_action` returns `returncode == 0` and the child's stdout for a fake script that exits 0;
   `returncode == 3` and the stderr text for a fake that fails; `timed_out is True`,
   `returncode is None` for a fake that outlives a short `timeout`; `returncode is None` with an
   `OSError` message for a missing executable. No Qt needed in these tests.
3. Output is bounded: a fake printing more than `OUTPUT_LIMIT` bytes yields `output` ≤ ~64 KiB plus
   a `[output truncated]` marker, and the tail (not the head) is kept.
4. `run_action` never shells out: the fake child receives its arguments exactly as given, including
   one argument containing spaces.
5. `VerifyDialog` shows the exact title and body strings above (substrings: the id, the project,
   `does not accept the work`), `Cancel` is the default button, `Run verify` is not, and Esc
   rejects the dialog (constructed directly in a test, not through the window).
6. `verify_button` is disabled with the kit's `next_action` in its tooltip when the selected task is
   `in_review`, `approved`, `done`, `draft`, `specced`, `blocked` or `needs_design`, and enabled for
   `in_progress` and `verifying`; disabled with no selection.
7. Cancelling the dialog runs nothing: `verify_task` is not called and no button is disabled.
8. Confirming starts exactly one job; while it is blocked (fake `verify_task` waiting on a
   `threading.Event`) the buttons and Refresh are disabled, `action_status` contains
   `verify running`, and the window still processes events; after release, `action_status` equals
   the fake outcome's `summary`, the board re-renders from the refreshed state, and buttons are
   re-enabled according to the new status. Deterministic: event-driven, no sleeps, no clock (T2).
9. A non-zero result is reported as a refusal, not a success: `summary` and `action_output` contain
   `exited 3` and the child's stderr tail, and neither the summary nor the label contains `green` or
   `accepted`.
10. A verify whose tiers fail but exits 0 is reported from the re-read: with `status_after ==
    "in_progress"` and `last_run.result == "fail"`, `action_status` contains `in_progress` and does
    not contain `green`.
11. Closing the window while a job is running is refused with the exact wording above; the window
    stays open.
12. The status label contains `read-only` and `actions: aiw only`; the old label assertions in
    `tests/test_app_smoke.py` stay green.
13. A job that raises is reported, not swallowed: with a fake `verify_task` raising `RuntimeError`,
    `action_status` contains `action failed: RuntimeError` and the action buttons are enabled again.
14. The board writes nothing itself: no file is created or modified by `projectboard` in this task
    other than through the `aiw` child. V4 hashes prove it.
15. V0, V1 and V2 green with a run log in `.agentic/runs/`.

## Out of scope

- Accept and Close (FOUNDATION-07, FOUNDATION-08). `actions.py` must not contain their argv
  builders yet.
- `aiw status`, `aiw sync`, `aiw advance`, `aiw handoff`, `aiw log`, `aiw decision`, `aiw new`,
  `aiw route`, `aiw ctx`, `aiw verdict` — none of them is reachable from the board, now or later,
  without a new decision.
- Streaming output live, cancelling/killing a running pipeline, progress bars, per-tier buttons.
- Any change to `model.py`, the read-model types, the detail pane's fields, or `Board`'s surface.
- Auto-running anything: no verify on selection, on refresh, on timer or on launch.
- Keyboard shortcuts for actions.

## Files expected

- src/projectboard/actions.py
- src/projectboard/dialogs.py
- src/projectboard/app.py
- tests/test_actions.py
- tests/test_dialogs.py
- tests/test_app_actions.py

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
  <!-- A human must see the dialog, the running state and the report; that is the point of the task. -->
- Manual (V4):
  1. `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects`, open the board.
  2. Select an `in_progress` task with a real pipeline. Its `Verify…` button is enabled; selecting
     an `in_review` task disables it and the tooltip shows the kit's next action word for word.
  3. Click `Verify…`, read the dialog, press `Cancel`. Nothing runs: hash the projects' `.agentic`
     trees before and after — identical.
  4. Click `Verify…` → `Run verify`. While it runs, drag the window and switch tabs (it stays
     responsive), buttons and Refresh are disabled, and the status line says a verify is running.
  5. When it finishes: a new `.agentic/runs/<ID>-*.log` exists, the task row shows the status the kit
     recorded (`in_review`, or `in_progress`/`needs_design` if a tier failed), and the detail pane
     shows the new `last run`. The report line states the exit code, the status and the run path.
  6. Run it once on a task whose pipeline fails. The report shows `exited <n>` (or the fail result),
     the tail of the output, and no claim of green/accepted.
  7. Try `aiw accept`/`aiw close`/`aiw advance` anywhere in the UI: they are not present. Only the
     terminal can do them at this point.
  8. Hash the rest of each project (everything except `.agentic/runs/**` and the verified task's
     `TASK.yaml`/`LOG.md`/`EVIDENCE.md`/`transitions.jsonl`): unchanged.

## Risks / unknowns

- Verify increments `verify_cycles`, and three failed cycles make the kit set `needs_design`. The
  status gate (`in_progress`/`verifying` only) plus the dialog plus a non-default button is the
  mitigation; the board must never add a "verify all" or a keyboard shortcut.
- `aiw verify` can run for minutes. There is no cancel in v1 (killing it would leave a half-written
  run log), so `closeEvent` refuses while it runs; the human can end the process if it is truly
  stuck, and the child `aiw` keeps running on Windows.
- `verify_task` calls `board.refresh()` from the worker thread while the GUI thread may serve a
  detail load. `Board.refresh` assigns `states` in one statement and clears the memo; worst case a
  concurrent detail read returns pre-refresh data for the task it is already showing, and the
  re-render requests it again. Do not add locks or a second refresh on the GUI thread.
- `verify` with `timeout=None` is deliberate: a fixed number would kill a legitimate pipeline. The
  kit bounds nothing, so a hung child means the board cannot be closed cleanly.
- `app.py` is 274 lines; `Q4` caps files at 400. If the action bar pushes it over, move `ActionBar`
  into `dialogs.py` without changing behaviour.

## Open questions

- None. Which commands exist is decided here, not by the builder (S3).

## 5b. Files this task may touch (scope guard)

- `src/projectboard/actions.py`
- `src/projectboard/dialogs.py`
- `src/projectboard/app.py`
- `tests/test_actions.py`
- `tests/test_dialogs.py`
- `tests/test_app_actions.py`

Forbidden to edit in this stack: `.venv/**`, `venv/**`, `env/**`, `site-packages/**`, `__pycache__/**`, `*.pyc`, `*.pyo`, `*.egg-info/**`, `build/**`, `dist/**`, `*.whl`, `.mypy_cache/**`, `.ruff_cache/**`, `.pytest_cache/**`, `htmlcov/**`, `.coverage`, `*.spec`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `requirements.lock`, `*.dll`, `*.so`, `*.dylib`, `*.exe`, `*.pyd`, `*.onnx`, `*.pt`, `*.pth`, `*.tflite`, `models/**`, `*.sqlite`, `*.sqlite3`, `*.db`, `.env`, `.env.*`

Contract files (need `type: contract`): `src/core/ports.py`, `src/core/models.py`, `src/core/catalog/schema.sql`
