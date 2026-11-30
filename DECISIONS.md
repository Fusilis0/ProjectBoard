# DECISIONS.md — ProjectBoard

The ledger of **decisions**, not of changes. Newest first. Append-only: to change a decision, add a
new entry and mark the old one `superseded by <new entry>`.

**Belongs here:** contract changes, dependency additions, architecture choices, a rule in
`PROJECT_RULES.md` being broken or rewritten, a `needs_design` outcome, anything you would have to
re-explain to a new model tomorrow.

**Does not belong here:** implementation detail, task status, bug reports, "we renamed a variable".
Those live in `TASK.yaml`, `LOG.md` or the changelog. A decision that lives only in a chat did not
happen.

**Entry format**

```markdown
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

## 2026-11-30 — Free models are the default; paid is opt-in

**Status:** accepted — changes the shipped default of "Cheapest paid tier map" (CONFIG-02); the Models dialog and the config-write decision are unchanged.

**Alternatives considered:**
- **Ship the cheapest paid map by default** — the worker's CONFIG-02 choice. Rejected after the human's $10 concern: it spends credit on routine tasks without a look at the price first.
- **Ship the free map, with paid one click away in Models** — chosen. The free models are $0 and enough for routine work; the paid map is a visible, priced option for hard tasks or when a free run fails.
- **Remove paid models entirely** — no. The human added $10 specifically to have the option.

**Decision:** The project's `.opencode/opencode.jsonc` ships the free map: worker `opencode/deepseek-v4.1-flash-free`, designer `opencode/beam-free#high`, verifier `opencode/beam-free#high`, technical-designer `opencode/big-pickle`, scout `opencode/mimo-v2.6-flash-free`, scribe `opencode/flint-40b-free`. The Models dialog lists the paid models with prices and lets the human switch each role; the paid map is not the default.

**Rationale:** The human wants the $10 to last and asked for the cheapest capable option per tier. Free is the cheapest; paid is an explicit upgrade, not a default spend.

**Consequences:** CONFIG-02's "cheapest paid tier map" is no longer the shipped default; its config write and the Models dialog remain. The human can select any paid model in the dialog and the dialog shows the price. The verifier stays distinct from the worker (both `beam-free#high`? The verifier is `beam-free#high`, the worker is `deepseek-v4.1-flash-free` — distinct).

**Generated tasks:** none (config default; CONFIG-02 is the paid option).

---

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

## 2026-10-21 — v5: the board observes; it never runs a workflow action

**Status:** superseded in part by 2026-11-29 — the board is a chat client, not a workflow operator; the no-`aiw`-write rule still holds.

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

## 2026-10-19 — Project discovery: scan a configured root, keyed on `.agentic/tasks/`

**Status:** accepted

**Alternatives considered:**
- **Scan a configured root** (`<root>/*/.agentic/tasks/`) — nothing to keep in sync by hand; the root is one line to set. Costs an explicit root anyway, and can surface trees the human forgot about.
- **Explicit list of project paths in a config file** — fully predictable, no scanning. A new project stays invisible until someone edits the config, which is the failure mode that makes dashboards untrustworthy.
- **Walk the whole filesystem for `.agentic` directories** — no configuration at all, and unacceptably broad: it would descend into unrelated trees, take an unbounded amount of time, and read directories nobody intended to expose to a tool.

**Rationale:** Scanning keeps the board honest without a hand-maintained list, and an explicit root bounds it. §11.3 suggested discovering on `.agentic/config.yaml`; this decision keys on the `.agentic/tasks/` **directory** instead, because `config.yaml` is declared human-owned by rule 3 of every project's `AGENTS.md` and this project does not open it, not even as an existence probe. A directory check gives the same answer and keeps the fence absolute rather than "almost".

**Consequences:** ProjectBoard needs one piece of configuration — the root — and that is the only path-shaped value in the project, supplied by the user at run time rather than hardcoded in source (Q3). A project with no `.agentic/tasks/` yet is invisible; that is acceptable and identical to "a project with zero tasks". Multiple roots, if they are ever needed, are a list, not a broader walk.

**Generated tasks:** Phase 2's board task (not yet created).

## 2026-10-19 — No write surface in v1: the board shows the human's next step, and does not perform it

**Status:** superseded by 2026-10-21 - Actions run through `aiw`, in a separate layer, with the gates intact; reinstated by 2026-10-21 - v5: the board observes; it never runs a workflow action

**Alternatives considered:**
- **Terminal-only; the board renders the exact command with a copy button** — `BRIEF.md` §4.6's recommendation. Zero risk of an accidental irreversible transition.
- **A `close`/`done` button with the DoD checklist and typed task-ID confirmation** — more capable; still converts deliberate human acceptance (V4) into a click, and needs a write path before read-only is even habitual.
- **Approve / block buttons in v1** — §8 defers actions to Phase 3 for the stated reason: the read-only board must be habitually used first, or the write path is designed against imagined use.

**Decision:** v1 has no write surface at all, and `close`/`done` is not a button even later. The human's requirement, in their own words, is to "clearly see if there is a test needed, with clean briefs" — the value is in the *clarity of the next step*, not in automating it. So the board makes the next step unmistakable, including labelling an `in_review` task as awaiting the human and not an agent (§8 Phase 2), and surfaces the exact command to paste.

**Rationale:** The single transition that carries human acceptance is `close`; a button there converts a deliberate act into a stray click, and the whole workflow's evidence chain depends on that act staying deliberate. Approve/block are lower-risk but earn nothing before the read-only board is in daily use, and building them first is designing against an imagined workflow. The user explicitly said a close button is "not a big problem" while clarity is the goal — which is the same conclusion with a weaker reason, and the stricter reading is the one that cannot do harm.

**Consequences:** v1 reads files and shells out to nothing (`BRIEF.md` §4.1). `aiw` stays the only legal write path, invoked with `cwd=<project>`, and only from Phase 3 onward. Anything the board cannot do is instead shown as the command to type, which is also what keeps the tool non-agentic (§4.5). V4 acceptance is never simulated by the tool.

**Generated tasks:** none; Phase 3's action task, if it is ever wanted, needs a new decision.

## 2026-10-19 — Verifier findings stay unpersisted; `REVIEW.md` is raised against the kit

**Status:** accepted

**Alternatives considered:**
- **Leave it, and note the gap** — `in_review` shows no record of what the verifier found, because `/verify` runs the pipeline and the adversarial findings live only in that chat.
- **Make the verifier write `.agentic/tasks/<ID>/REVIEW.md`** — closes the gap and gives `in_review` something to show. Changes the kit's `commands/verify.md` and the workflow's conventions for every project.

**Rationale:** This is a workflow change that lands in the kit, not in ProjectBoard, so it cannot be verified by this project's pipeline and would sit outside its scope guard (S1). It is also a convention change affecting every project, which means it needs its own decision and its own task in the kit rather than a drive-by edit from here.

**Consequences:** Phase 2's task detail view has a known hole: `in_review` can show the run log and the diff, but not what the verifier objected to. The board must not paper over it with an empty-looking section that implies "nothing was found". Raised on the roadmap as a kit item.

**Generated tasks:** none here; a kit task is owed.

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

