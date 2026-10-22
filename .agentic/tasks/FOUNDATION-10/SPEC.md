# SPEC: FOUNDATION-10 - README and the app icon inside the package (window + taskbar)

> Section names are fixed. Acceptance criteria must be numbered and independently checkable.

## Goal
Two presentation gaps, both asked for by the human in one breath:
1. The repo has no front page. Add `README.md`: what the board is, what it refuses to do, how to run
   and test it, and a picture of the window.
2. The window and taskbar still show the Python icon. Ship `projectboard.ico` **inside the package**
   and make the app use it, so the running window carries the same mark as the desktop shortcut.

## Contract
- No contract change. `Board`, the read-model types and the kit's `--json` payload are untouched (A1).
- The board stays read-only; the README describes it, it does not promise anything new (S2).
- The icon is an asset, loaded read-only from the package directory; no network, no write (rule 4).
- No new dependency: the icon is loaded with `QIcon`, already part of PySide6 (P2). The screenshot is a
  static PNG committed to the repo.

## Acceptance criteria
1. `README.md` exists at the repo root and states, in this order: what the project is, the read-only
   promise, a screenshot of the window, how to install/run, how to test, and the repo layout.
2. Every command in the README actually works from a clean shell (`pip install -e .`, `python -m
   projectboard --root <dir>`, the three quality commands).
3. `src/projectboard/projectboard.ico` exists and is byte-identical to the repo-root `projectboard.ico`.
4. The running window's title bar and taskbar show that icon: `MainWindow.windowIcon()` is not null and
   offers the icon's sizes, and the human sees it on a launched window.
5. `pyproject.toml` carries the icon as package data, so an installed package still has it.
6. The app still starts and renders exactly as before when the icon file is missing (a null icon, no
   traceback) - the icon is cosmetic and must never be a startup dependency.
7. V0, V1 and V2 are green, and the human has looked at the window (and the repo page) and said it looks
   right.

## Out of scope
- No change to the layout, the skin, the read model or the kit contract.
- No new screenshot automation in the test suite (the PNG is a committed asset, not a build step).
- No `LICENSE`, CI workflow or badges: none was asked for.
- The desktop shortcut keeps pointing at the repo-root copy; both copies are the same file.

## Files expected
- README.md
- projectboard.png
- src/projectboard/projectboard.ico
- src/projectboard/app.py
- pyproject.toml
- tests/test_app_smoke.py

## Verification
- Tiers: v0, v1, v2
- Artifact: user-visible
- Manual (V4):
  1. Open the board (desktop shortcut, or `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects`).
  2. Look at the title bar and the taskbar button: they show the board mark, not the Python icon.
  3. Open https://github.com/Fusilis0/ProjectBoard and check the README renders with the window picture.

## Risks / unknowns
- Windows caches taskbar icons; a stale icon can survive one launch. Refresh with `ie4uinit.exe -show`.
- GitHub may cache the README render for a minute after the push.
- A committed screenshot shows real task titles from `ARCA9_Projects`; the repo is private, which is why
  that is acceptable - noted here so the choice is visible.

## Open questions
- (none)
