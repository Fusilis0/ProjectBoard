# AGENTS.md — ProjectBoard

ProjectBoard is a local desktop board over the `.agentic/` workflow state of the projects in
`C:\Users\PC\Documents\ARCA9_Projects`. It is read-only over project state and adds one local
OpenCode chat surface for prompts, session status, agent questions and Worker/Designer choice. It
shows which job is in flight and what the engine says is next. The v5 target is to replace that
command-shaped `next_action` with what the human must look at or decide (`BOARD-V5`). It must never
write project state, run an `aiw` write command, or stand in for a human decision.

The global loop rules are loaded already. This file adds only what is true for **this** project. The human talks
in the desktop app and never types a command.

## Stack and commands (you run these, never the human)

| | |
|---|---|
| Stack profile | `desktop-python` (see `.agentic/config.yaml`) |
| Install | `python -m pip install -e .` |
| Run | `python -m projectboard` |
| Tests | `python -m pytest -q` |
| Lint / types | `python -m ruff check .` · `python -m ruff format --check .` · `python -m mypy src` |

The verification pipeline is the `verify:` block in `.agentic/config.yaml`. Do not duplicate it here.

## The two chats

- **Designer** — decides the read model, the data contract with the kit, and the board's UX. Never writes code.
- **Worker** — implements, tests, launches the app, closes. Never redesigns the product.

If the human says *"you are the designer session of ProjectBoard"* or *"you are the worker session"*, adopt that
role and read `.agentic/sessions/designer.md` or `.agentic/sessions/worker.md` first.

## Chat control

The board may act as a client of the **local OpenCode service**: discover it from its service file,
create or resume one session per project+role, send prompts, answer the agent's forms, switch
agent/model, and interrupt. It never runs `aiw verify/done/verdict/accept/close/advance`, never writes
`.agentic/`, and never records acceptance. "Looks good" prefills when the prompt box is empty; if the
human typed text, the board merges it and sends. The worker records the human's words with
`aiw done <ID> --said "..."`. The boundary is C1-C7 in `docs/domains/cockpit.md`; the design is
`docs/design/cockpit.md`.

## Layout

```
src/projectboard/   app.py (render), model.py (read model), cockpit.py (Chat tab), control.py (local chat client), __main__.py
tests/
docs/design/        design notes, one per topic
docs/domains/       what each area is and its invariants
.agentic/           task ledger, run logs, session memory
```

## Project-specific rules

1. **Read-only over `.agentic/`, always.** The board never writes, moves, closes, accepts or verifies
   another project's state. It may act as a chat client to the local OpenCode service (sessions, prompts,
   forms, agent/model, interrupt); that is chat state, not project state. The one config write is the Models
   dialog's change to the six agents' model strings in the project's `.opencode/opencode.jsonc`, on an explicit
   click, validated before and after (PROJECT_RULES S6, DECISIONS 2026-11-30); it never writes `.agentic/`.
2. **It never turns a human decision into a click.** It may show what to look at and what is waiting, and it
   may prefill a prompt. The human still says "looks good" or "change this" in chat; the board never records
   `aiw done --said`.
3. **The kit's `--json` output is the contract.** Parse it; do not re-derive workflow state from `TASK.yaml` or
   from prose.
4. **No network beyond the local OpenCode service. No telemetry.** It is a local tool.
5. **One unreadable project must not crash the board.** The failure mode is a per-project warning.

## What "done" means here

1. The pipeline is green for the change.
2. A UI change needs the human to look at the running window and say **looks good**.
3. The worker closes it: `aiw done <ID>` for non-visual work, `aiw done <ID> --said "<their words>"` for UI.

## Known gap after the v5 change

The Chat tab is the control room: prompts, session state, forms and role choice live there. The Project tab
still renders the engine's `next_action` — the old "next command" idea. Adapting the headline to show **what the
human must look at or decide** is `ROADMAP.md` item `BOARD-V5`. That is a task, not a drive-by edit.

## Where the state lives

- `.agentic/tasks/<ID>/` — `TASK.yaml`, `SPEC.md`, `CONTEXT.md`, `EVIDENCE.md`, `HANDOFF.md`, `LOG.md`
- `.agentic/runs/` — verification logs
- `.agentic/sessions/` — the designer's and worker's memory, plus `transfer.md`
- `ROADMAP.md` — the queue; `DECISIONS.md` — the decisions that constrain future work

If it matters, it is in a file. If it is in a file, the next chat can find it.
