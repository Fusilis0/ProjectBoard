# ProjectBoard

A local desktop board over the Agentic Workflow Kit state of the projects in one folder. It is
read-only over project state and adds a **Chat** tab that is a client of the local OpenCode service:
prompts, session status, the agent's questions, and Worker/Designer choice without a terminal.

![The board, terminal skin, one task selected](projectboard.png)

It reads each project's `.agentic/` ledger through the kit's JSON: `aiw list --all --json` for the board,
`aiw show <ID> --json` for the selected task's detail. Then it shows:

- every project's tasks grouped by status, with what each one is waiting on;
- an inbox of everything waiting on **you** — the human gate, across all projects;
- for the selected task, a banner with what the engine says happens next, and the detail: files, tier,
  artifact, verify cycles, last run log.

## The promise: read-only over project state, a local chat client

There is no verify, accept, close, approve or migrate button — not disabled, simply absent. The board
never runs an `aiw` write command, never writes another project's state, and never turns a decision into a
click. You look, you say "looks good" or "change this" in chat, and the agent records it.

The Chat tab is the one outbound surface. It may create or resume one OpenCode chat per project + role,
send a prompt, answer the agent's question, switch agent/model, interrupt, and show the session state. It
never performs an `aiw` action and never records acceptance.

Two related guarantees:

- **One broken project cannot take the board down.** An unreadable project becomes a warning row; the rest
  still render.
- **Local only.** It reads `.agentic/` and talks to the local OpenCode service on `127.0.0.1`; no
  telemetry and no other network.

## The Chat tab

Open **Chat**, choose **Worker** or **Designer**, then **Start / resume**. The board finds the existing
chat for that project and role, or creates one if none exists. The model box shows the agent's configured
model and the enabled models; **Agent default** restores the configured one.

- **Send** (or Ctrl+Enter) sends the prompt.
- **Looks good** prefills `looks good` when the box is empty. If you typed more, it merges `looks good` and
  your text and sends. The worker records your words with `aiw done --said`; the board never closes the
  task.
- **Do the open tasks** and **Explain status** use the same prefill/merge rule.
- **Stop** asks the agent to stop the current run.
- **Transcript** shows the selected chat's latest messages in the agent's own words: yours, the agent's text,
  and one line per tool call with its status. It is read-only, shows the newest 80 messages, follows the
  newest line while you are at the bottom, and stays put when you have scrolled up. Reasoning is not shown.
- When the agent asks a question, each option is a button whose tooltip is the option's description. A
  custom answer box appears when the agent allows one.
- The tab polls while it is visible. If the service is down it shows the reason; the Project and Waiting
  on me tabs still work.

The Chat tab needs the OpenCode desktop app running. The board discovers the service from
`~/.local/state/opencode/service.json` (or `OPENCODE_SERVICE_FILE`). If it is missing, the tab is disabled
with a message and the rest of the board still works.

## The Models dialog

**Models...** (next to Refresh) chooses the model each agent uses for the selected project: `worker`,
`designer`, `verifier`, `technical-designer`, `scout` and `scribe`. It lists the enabled models with their
base price per 1M tokens (input / output), and a variant where the model has one, such as `high`.

- **Save** writes only those six `model` lines in the project's `.opencode/opencode.jsonc`. Comments and
  line endings are kept. The file is checked before and after the change, and the save is refused if it
  changed while you were choosing. Nothing else in the project is touched, and the board never writes
  `.agentic/`.
- **Saving does not reload the running OpenCode service.** The dialog compares what it saved with what
  the service reports. If they differ, it names the agents that still run the old model and shows
  **Reload service config**. That reload rebuilds the service's configuration and cancels pending
  questions, so it is a separate click.
- With the OpenCode service off, the dialog says so and Save is disabled. With no
  `.opencode/opencode.jsonc` in the project there is nothing to change, and the dialog says that too.

## Applying the model map to another project

The six agent models are per project: the `agents` block in that project's
`.opencode/opencode.jsonc`. The kit's `opencode/opencode.jsonc` is the template; the global
`~/.config/opencode/agents/*.md` files are the defaults, and a project's config overrides them.

- **Fresh project.** `aiw init` in the new folder copies the kit template and creates `.agentic/`;
  `install.ps1` writes the global agents. Point the board's `--root` at the folder's parent, select the
  project, and use **Models...** later to tune it.
- **Existing project.** Select it in ProjectBoard, open **Chat → Models...**, change the six roles and
  press **Save**. The dialog writes only the model strings and offers the service reload. You can also
  copy the `agents` block from the kit template or another project.
- **Free is the default; paid is opt-in.** The dialog shows the per-1M price for every enabled model.
  The free map costs $0; a paid model is one explicit choice per role.
- **The human does not edit this by hand.** In chat, say "set up the workflow for <folder>" or "apply
  the model map to <project>"; the agent runs the kit and the board.

## Requirements

| | |
|---|---|
| OS | Windows 10/11 |
| Python | 3.11 or newer |
| GUI | PySide6 6.12 (pulled in by the package) |
| Kit | Agentic Workflow Kit, with `aiw` on `PATH` or `AIW_KIT` set to the kit folder |
| Chat tab | OpenCode desktop app running locally (optional; the board works without it) |

`aiw` is resolved in that order: `AIW_KIT`, then `cmd /c aiw` on `PATH`. If neither works, the board still
opens and shows the warning instead of a task list.

## Install and run

```
python -m pip install -e .
python -m projectboard --root C:\path\to\projects
```

`--root` is the folder whose immediate children are the projects to read. It is never hardcoded: pass
`--root`, or set `PROJECTBOARD_ROOT`. With neither, the board exits with `--root (or PROJECTBOARD_ROOT) is
required`; with a root it cannot read at all, it prints the reason and exits non-zero instead of opening an
empty window. A single unreadable *project* under a good root is different: that becomes a warning row and
the rest still render.

The window and taskbar carry `projectboard.ico`; it ships inside the package
(`src/projectboard/projectboard.ico`) so an installed copy still has its mark. The same file also sits at the
repo root, ready for a desktop shortcut.

## Development

```
python -m ruff check .
python -m ruff format --check .
python -m mypy src
python -m pytest -q
```

The tests are deterministic and headless: Qt runs on the `offscreen` platform with a fake board and a fake
OpenCode client, so no display, network, real kit or real session is needed.

## Layout

```
src/projectboard/app.py        the window: renders, decides nothing
src/projectboard/cockpit.py    the Chat tab: prompts, status, question buttons
src/projectboard/control.py    the local OpenCode client (Qt-free)
src/projectboard/modelconfig.py     read/save the six model strings in `.opencode`
src/projectboard/models_dialog.py   the Models dialog: free/paid choices and prices
src/projectboard/transcript.py      a chat's messages as plain items and text (Qt-free)
src/projectboard/transcript_pane.py the Chat tab's read-only transcript pane
src/projectboard/model.py      the read model over `aiw ... --json`
src/projectboard/__main__.py   entry point and argument parsing
tests/                         offscreen Qt tests and read-model tests
docs/design/                   design notes, one per topic, with the reasons
docs/domains/                  what each area is and the invariants it keeps
.agentic/                      the ledger: tasks, specs, run logs, session memory
AGENTS.md                      the loop rules this project follows
PROJECT_RULES.md               this project's invariants (S1, A2, T2, DD3, …)
DECISIONS.md                   decisions that constrain future work
ROADMAP.md                     now / next / later / not doing
```

## How it reads the kit

- The kit's `--json` output is the contract. The board parses it; it never re-derives workflow state from
  `TASK.yaml` or from prose.
- Detail loads on a worker thread and is memoized until the next **Refresh**, so selecting a task paints
  the banner immediately and never freezes the window.
- Long work stays out of the view: the banner is painted from memory, the pane says `loading detail…`, and a
  result that arrives after a newer selection (or a refresh) is thrown away.

The banner currently shows the engine's `next_action` verbatim, which is still command-shaped. Replacing it
with *what the human must look at or decide* — and which chat holds the work — is `ROADMAP.md` item
`BOARD-V5`.

## Status

Phase 0 (throwaway spike) through the foundation layer are done: read model, window, refresh, the
off-thread detail pane, and the terminal skin. The local cockpit is built: the Qt-free control client,
the Chat tab (prompts, full transcript, question buttons, Worker/Designer and model choice) and the
Models dialog (free/paid choices with prices, saved to the project config). What is queued, parked and
abandoned is in `ROADMAP.md`; what this project refuses to become is in `DECISIONS.md`.
