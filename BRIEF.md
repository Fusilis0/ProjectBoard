# BRIEF — ProjectBoard (working name)

> Handoff document. Written 2026-10-19 by the builder agent from the SmartPhotoAlbum session,
> at the human's request. **This is a brief, not a SPEC.** The architect owns the SPEC.
> Read this file in full before running anything.

---

## 1. What to build

A small, local, **read-only-by-default** dashboard that visualises the state of the agentic
workflow across one or more projects: which tasks exist, what state each is in, **what the human is
supposed to do next, and the exact command to type**.

The human's own words for the problem:

> "it's hard for human to track all the progress. especially it's not visualized. I don't know what
> to do after tasks are done, where to talk, etc. This GUI would help me understand what we are
> doing, what is the next step, what prompt should I enter to opencode app to continue the next
> step."

Nothing agentic. This is a **viewer with a few buttons**, not an orchestrator. It must never run a
model and never spawn an agent.

---

## 2. Where the data lives (nothing needs a database)

The workflow keeps all state in files on disk, deliberately. `aiw` never invented a schema you
can't see. That is why this project is cheap.

| Path | Contents |
|---|---|
| `<project>/.agentic/tasks/<ID>/TASK.yaml` | machine state: `status`, `tier`, `type`, `domain`, `files:`, `contract_files:`, `attempt_count`, `verify_cycles`, `blocked_reason` |
| `<project>/.agentic/tasks/<ID>/SPEC.md` | the contract. Numbered acceptance criteria (the CLI counts them with `^\s*\d+\.`) |
| `<project>/.agentic/tasks/<ID>/LOG.md` | append-only history table: `When \| Actor \| Event \| Evidence` |
| `<project>/.agentic/tasks/<ID>/HANDOFF.md` | generated resume point (≤40 lines) |
| `<project>/.agentic/tasks/<ID>/CONTEXT.md` | generated assembled brief. **Large (~31 KB) — never render it whole** |
| `<project>/.agentic/runs/<ID>-<timestamp>.log` | per-V-tier command, exit code, output tail. The objective evidence |
| `<project>/.agentic/config.yaml` | `stack`, `verify` commands, `acceptance` list, `paths`, quota |
| `<project>/.agentic/quota.log` | request ledger |
| `<project>/ROADMAP.md`, `<project>/DECISIONS.md`, `<project>/PROJECT_RULES.md` | already well-structured markdown |
| `<project>/docs/domains/*.md` | per-domain invariants |

Real example, `SmartPhotoAlbum/.agentic/tasks/FOUNDATION-01/TASK.yaml`:

```yaml
id: FOUNDATION-01
kind: task
status: in_review        # <- the thing the board renders
type: normal
stack: desktop-python
files: [pyproject.toml, src/core/__init__.py, ...]   # the enforced scope guard
tier: T1
attempt_count: 0
verify_cycles: 0
```

---

## 3. What already exists — do NOT re-implement any of this

**Kit location:** `C:\Users\PC\Desktop\Agentic Workflow Kit`
**CLI:** `C:\Users\PC\Desktop\Agentic Workflow Kit\tools\aiw.py` (single-file Python CLI)
**Profiles:** kit `tools/profiles/*.yaml`
**OpenCode agents/commands:** `C:\Users\PC\.config\opencode\agents\*.md`, `commands\*.md`

### 3a. The state machine is already written down as data (`aiw.py` ~line 62)

```python
TRANSITIONS = {
    "draft": {"specced", "approved", "blocked", "needs_design", "abandoned"},
    "specced": {"approved", "draft", "blocked", "needs_design", "abandoned"},
    "approved": {"in_progress", "specced", "blocked", "needs_design", "abandoned"},
    "in_progress": {"verifying", "in_review", "blocked", "needs_design", "abandoned"},
    "verifying": {"in_review", "in_progress", "blocked", "needs_design", "abandoned"},
    "in_review": {"done", "in_progress", "blocked", "needs_design", "abandoned"},
    "blocked": {...},
    "needs_design": {...},
    "done": {...},
    "abandoned": {...},
}
```

Columns = states, cards = tasks, every legal drop target is already declared. Render this table;
do not invent your own transitions.

### 3b. "What do I do next?" is already computed (`aiw.py` ~line 1655)

`_derive_next_action(task)` maps every state to the exact command:

```python
{
    "draft": f"Fill in .agentic/tasks/{tid}/SPEC.md, then /approve {tid}",
    "specced": f"/approve {tid} if the SPEC is right, otherwise edit it first",
    "approved": f"/task {tid} (attach .agentic/tasks/{tid}/CONTEXT.md first)",
    "in_progress": f"/task {tid} - continue the build, then aiw verify {tid}",
    "verifying": f"aiw verify {tid}, then /verify {tid}",
    "in_review": f"Review the diff, do the V4 manual step, then aiw close {tid}",
    "needs_design": f'/design "{title} - the root cause may be architectural"',
    "blocked": "Resolve the blocker or park it and start the next task",
    "done": "nothing - pick the next task with `aiw next`",
}
```

**This is the feature the human is actually asking for.** The board's headline element is not the
task list — it is a per-project banner showing this exact string, big, with a copy button. Surface
it, don't reinvent it.

### 3c. `aiw` is the only legal write path

`cmd_status` (aiw.py ~1717) is the single validated mutation and does far more than set a field:

- refuses `done` outright: *"`done` is only reachable through `aiw close` — it is a human gate, on purpose"*
- refuses `approved` if `SPEC.md` still contains `<EDIT` or has no numbered criteria
- enforces `wip_limit` (default 1) on `in_progress` / `verifying`
- appends to `LOG.md`

`cmd_close` (~1758) additionally prints a 6-point Definition-of-Done checklist, **requires an
interactive `y` confirmation**, and refuses to close if no run log exists for the task.

**Consequence: the board must shell out to the CLI, never write YAML itself.** If the board sets
`status: approved` directly in `TASK.yaml`, `LOG.md` stops recording it — and `LOG.md` is the only
append-only truth in the system. The log becoming a lie destroys the whole evidence chain.

Invoke with the project as the working directory, because `aiw` resolves `project_root()` from
`cwd`:

```python
subprocess.run(
    ["aiw", "status", task_id, "approved"], cwd=project_path, capture_output=True, text=True
)
```

`aiw` is a Python script in the kit; on Windows the reliable form is
`[sys.executable, <kit>/tools/aiw.py, ...]`, or add the kit to PATH.

---

## 4. Hard constraints

1. **Read-only in v1.** Reads files, shells out to nothing. Ship this first and use it.
2. **Writes (v1.2) only via `aiw`** with `cwd=<project>`. Never patch YAML/Markdown by hand.
3. **Never touch `<project>/.agentic/config.yaml`.** It is named human-owned by rule 3 in every
   project's `AGENTS.md`.
4. **No network. No telemetry. No accounts. Localhost only.** The data is the user's private
   project history.
5. **Nothing agentic.** Do not spawn OpenCode sessions, do not call models, do not "start a task".
   If a button would begin agent work, the button is wrong — show the command instead and let the
   human paste it into the app.
6. **Do not make `close`/`done` a one-click action.** `aiw close` is the single transition that
   carries *human acceptance* (V4). A `--yes` button converts a deliberate act into a stray click.
   If it must exist: render the DoD checklist from `cmd_close` first and require the human to type
   the task ID to confirm. Recommendation: omit it entirely in v1.
7. **Do not render `CONTEXT.md` in full.** It is generated, ~31 KB, and duplicates the SPEC.
8. No secrets, no absolute paths in source (config file or env instead). Same rules as any project
   here.

---

## 5. Prerequisite: `aiw` has no machine interface

Verified: `aiw.py` contains **no `--json` flag** on any subcommand. So the board has two options:

- **Parse YAML/Markdown directly.** Works today, but hardcodes a schema that lives *outside every
  repo* into your UI. The first kit tweak renames a field and the board silently renders `None`.
- **Add `--json` to `aiw list` / `aiw show` / `aiw next` / `aiw status`.** Small change, and then the
  board is a dumb renderer while the kit owns the schema.

**Recommended: do this first, as its own task in the kit.** Note the consequence: the moment a
second program reads `TASK.yaml`, that format stops being an implementation detail and becomes a
**contract** — which under this workflow's own rules (A1, P1) means a `DECISIONS.md` entry. The kit
would apply its rules to itself, which is a good sign, not a problem.

---

## 6. Stack — the architect must decide, with a decision entry

Three credible options. Do not let this be decided by whoever types first.

| Option | For | Against |
|---|---|---|
| **PySide6 desktop** | Reuses the existing `desktop-python` profile; real folder picker; consistent with the main project | Becomes the *first Qt code* in this world, before SmartPhotoAlbum has a UI. A second PySide6 app to maintain |
| **Local stdlib web page** (`http.server` + one HTML file, no build step) | Least code; JSON is natural; open it in a tab and leave it | A local server (decision 9 rejected one for the main app, for a different reason); no native folder picker |
| **`aiw board` — a new subcommand in the existing CLI** (`rich` tables) | Lives where the data lives; one dependency; zero packaging | Not actually a GUI; weakest on "visualised" |

**Recommendation:** run the spike (§10). If the spike already delivers the "waiting on me" view,
consider the third option and skip the GUI — that is a real possible outcome, and finding it costs
one afternoon.

Regardless: **Phase this.** Read-only first. It is useful on day one and cannot corrupt anything.

---

## 7. Bootstrap (the project does not exist yet)

This is a normal project under the same workflow. Proposed location:
`C:\Users\PC\Documents\ARCA9_Projects\ProjectBoard\` (this brief already lives there).

```powershell
cd C:\Users\PC\Documents\ARCA9_Projects\ProjectBoard
aiw init --profile desktop-python     # or omit --profile to auto-detect
aiw setup "<the brief, condensed>"
aiw new "ProjectBoard: read-only cross-project task board reading .agentic state" --domain foundation
```

Then: architect writes the SPEC → human approves (`aiw status <ID> approved`) → `aiw ctx <ID>` →
`/task <ID>`.

**WIP rule: WIP = 1 per project.** This project may run in parallel with SmartPhotoAlbum, because
they are different projects. It may NOT run two tasks of its own at once.

**Profile caveat (inherited, unresolved):** the `desktop-python` profile lives only in the kit at
`tools/profiles/desktop-python.yaml`. A fresh clone of a project on another machine has
`stack: desktop-python` and no profile, and `aiw new` fails hard. Decide: commit a copy into
`.agentic/profiles/` or accept the machine dependency.

---

## 8. Suggested v1 scope

**Phase 0 — spike (throwaway, do not keep).**
Walk `**/.agentic/tasks/*/TASK.yaml` for a hardcoded list of project paths and print one table:
`project | id | status | waiting on | next action`. Terminal only. ~60 lines. Delete it after.

**Phase 1 — `--json` in the kit.**
`aiw list --json`, `aiw show <ID> --json`, `aiw next --json`. Include `next_action` from
`_derive_next_action`.

**Phase 2 — read-only board.**
- Tabs, one per project, from a small config file listing project paths
- Board view: tasks grouped by status, ordered by the CLI's own priority
  (`in_progress, verifying, in_review, approved, specced, draft, needs_design, blocked`)
- **A "Waiting on me" view** — the reason this project exists. Everything in `specced` (needs
  approval), `in_review` (needs review + V4 + close), `blocked`, `needs_design`, across all
  projects. This is the human's entire job in the system, and no terminal shows it across projects.
- **Per-project next-action banner** with the exact command and a copy button
- Task detail: SPEC acceptance criteria as a checklist, LOG.md history, latest run-log tail,
  `files:` scope, tier/type/attempts/cycles
- Project view: `ROADMAP.md` and `DECISIONS.md` rendered as markdown
- Explicitly mark the task that is **not** an agent's turn (e.g. `in_review` → "waiting on YOU, not
  an agent"). This is the single most common human confusion observed in practice.

**Phase 3 — actions (only after Phase 2 is habitually used).**
Approve (`draft`/`specced` → `approved`), block/unblock with a reason. Via `aiw` only. See
constraint 6 for `close`.

---

## 9. Known data warts the board must handle

1. **`.agentic/**` noise in scope checking.** A run log's `# changes:` header lists files written by
   `aiw` itself — e.g. `.agentic/quota.log`, `.agentic/runs/`, `LOG.md`, `HANDOFF.md`. A naive
   "scope violation" indicator will light up red on **every** task. Filter `.agentic/**` out of any
   scope view, or it becomes a guard everyone learns to ignore — which is how guards die.
2. **Verifier findings are not persisted.** `/verify` runs the pipeline (leaving a run log) and the
   verifier's adversarial findings exist only in that chat. So `in_review` shows no record of *what
   was found*. If the board is to be complete, propose that the verifier write
   `.agentic/tasks/<ID>/REVIEW.md`. That is a change to `commands/verify.md` and to the workflow's
   conventions — raise it, don't just do it.
3. **`aiw` is `cwd`-scoped.** No `--project` flag. Always pass `cwd=`.
4. **`CONTEXT.md` is generated and large.** Show its size/timestamp, not its contents.
5. **A project may have zero tasks.** That is the normal state right after closing.
6. **State is spread across two write paths:** `aiw verify` sets `in_review` on green, while
   `aiw status` handles the rest. Do not assume every status change has a matching LOG row — some
   are written programmatically.

---

## 10. Do this before building anything

There is already a `/spike` command for exactly this. Spend one afternoon on the **throwaway
terminal table** (§8 Phase 0) and look at it honestly.

- If it is 80% of what you wanted → you don't need a GUI, and you saved yourself a project.
- If you keep wanting to *click*, you have earned the GUI — and now you know which columns matter,
  which is the part nobody can guess in advance.

Write down which of the two happened. That result is the real input to the SPEC.

---

## 11. Open questions for the architect — do not guess these

1. Stack: PySide6 / local web page / `aiw board` subcommand? §6. Needs a `DECISIONS.md` entry.
2. Where does `--json` belong — the kit (`aiw.py`) or a wrapper? The kit is shared by every
   project, so it is the natural home, but it is also the human's file.
3. Does the board hold its own project list in a config file, or discover projects by scanning a
   root for `.agentic/config.yaml`? (Scanning is nicer, and needs an explicit root.)
4. Should verifier findings be persisted to `REVIEW.md` (§9.2)? That is a workflow change, and it
   exceeds this project's scope.
5. `close`/`done` as a button: yes with a typed confirmation, or terminal-only? §4.6.
6. Does this project get its own `AGENTS.md`/`PROJECT_RULES.md` created by `aiw setup`, or does it
   reuse the kit's? (Expected: its own, via `aiw setup`.)

---

## 12. Definition of done for Phase 2 (sketch — the architect will sharpen this)

1. Given a config file listing two project paths, the board shows a tab per project.
2. Tasks render grouped by status, using `TRANSITIONS` as the column set.
3. A "Waiting on me" view lists every task in `specced`, `in_review`, `blocked`, `needs_design`
   across all projects, with the project name.
4. Each task's next action matches `_derive_next_action` exactly, character for character.
5. A task in `in_review` is labelled as awaiting the **human**, not an agent.
6. The board makes **no write** to any file under `<project>/.agentic/` — verified by hashing the
   whole tree before and after a full session of use.
7. Renders correctly with a project that has zero tasks, and with a missing/unreadable `TASK.yaml`.
8. No network calls.

---

## 13. Non-goals (v1)

- Editing the SPEC, the roadmap or decisions from the board.
- Starting, stopping or driving agents.
- Running `aiw verify` — the pipeline is invoked by the human or the verifier, never by a viewer.
- Editing `config.yaml`.
- Cloud sync, sharing, collaboration, accounts, notifications.
- Anything for phones.
