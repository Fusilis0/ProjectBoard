# ProjectBoard

A local, read-only desktop board over the Agentic Workflow Kit state of the projects in one folder.

![The board, terminal skin, one task selected](projectboard.png)

It reads each project's `.agentic/` ledger through the kit's JSON: `aiw list --all --json` for the board,
`aiw show <ID> --json` for the selected task's detail. Then it shows:

- every project's tasks grouped by status, with what each one is waiting on;
- an inbox of everything waiting on **you** — the human gate, across all projects;
- for the selected task, a banner with what the engine says happens next, and the detail: files, tier,
  artifact, verify cycles, last run log.

## The promise: it observes, it never acts

There is no verify, accept, close, approve or migrate button — not disabled, simply absent. The board never
writes another project's state, never runs the pipeline on your behalf, and never turns a decision into a
click. You look, you say "looks good" or "change this" in chat, and the agent records it.

Two related guarantees:

- **One broken project cannot take the board down.** An unreadable project becomes a warning row; the rest
  still render.
- **No network, no telemetry.** It is a local tool over local files.

## Requirements

| | |
|---|---|
| OS | Windows 10/11 |
| Python | 3.11 or newer |
| GUI | PySide6 6.12 (pulled in by the package) |
| Kit | Agentic Workflow Kit, with `aiw` on `PATH` or `AIW_KIT` set to the kit folder |

`aiw` is resolved in that order: `AIW_KIT`, then `cmd /c aiw` on `PATH`. If neither works, the board still
opens and shows the warning instead of a task list.

## Install and run

```
python -m pip install -e .
python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects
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

The tests are deterministic and headless: Qt runs on the `offscreen` platform with a fake board, so no
display, network or real kit is needed.

## Layout

```
src/projectboard/app.py        the window: renders, decides nothing
src/projectboard/model.py      the read model over `aiw show --json`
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
off-thread detail pane, and the terminal skin. What is queued, parked and abandoned is in `ROADMAP.md`;
what this project refuses to become is in `DECISIONS.md`.
