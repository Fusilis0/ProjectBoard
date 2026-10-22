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
