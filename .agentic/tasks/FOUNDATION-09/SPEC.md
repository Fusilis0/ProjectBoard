# SPEC: FOUNDATION-09 - Terminal skin for the board: monospace, dark, boxed panels - same layout

> Section names are fixed. Acceptance criteria must be numbered and independently checkable.

## Goal
Give the board a terminal (TUI) skin - near-black background, monospace type, thin boxed panels,
coloured status accents - the way a `btop`-style dashboard reads. Nothing moves: every widget stays
exactly where it is, in the same order, with the same text. Only colour, type and borders change.

## Contract
- No contract change. `Board`, the read-model types and the kit's `--json` payload are untouched (A1).
- A2/A3 hold: the skin is presentation only - no new data, no parsing, no command, no business logic
  beyond "which colour belongs to this status".
- The widget set and order are fixed: project combo, Refresh, status label, the two tabs
  (Project / Waiting on me), the banner row with Copy, the detail pane.
- The kit's text is still shown verbatim; the skin never rewrites content.

## Acceptance criteria
1. The window renders on a near-black background in a monospace face, with thin frames around the tab
   pane, the trees and the column header bar - checked on a screenshot of the running window.
2. Nothing moves: the same widgets in the same places as before the change (side-by-side screenshots).
3. Text content is unchanged - the existing tests that assert banner and detail wording stay green.
4. Status group headers in the trees are tinted by status (draft dim, in_progress cyan, in_review
   green, blocked red, needs_design magenta, approved yellow); group order still comes from
   `group_by_status` and is not touched.
5. The banner carries a coloured left edge (green for an agent action, magenta for the human gate),
   the detail pane a dim one, and the status label dim green.
6. The whole skin lives in one block at the top of `app.py` - the palette, `STATUS_COLORS` and the
   `THEME` sheet - so it is re-tuned in one place.
7. V0, V1 and V2 are green, and the human has looked at the running window and said it looks right.

## Out of scope
- Any layout change: no new tab, column, button, panel, or reordering of items.
- The app icon inside the title bar / taskbar (its own small task).
- Any change to the read model, the kit contract or the workflow behaviour.
- (Amended 2026-10-22 after review) The native title bar **is** themed, with one DWM call
  (`DWMWA_USE_IMMERSIVE_DARK_MODE`): a light Windows title bar next to a dark board breaks the look
  the human asked for. The DWM call is cosmetic, guarded by platform and exception checks, and the
  human sees the result before this task closes.

## Files expected
- src/projectboard/app.py
- tests/test_app_smoke.py

## Verification
- Tiers: v0, v1, v2
- Artifact: user-visible
- Manual (V4):
  1. Open the board (desktop shortcut, or `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects`).
  2. Look for: dark panels, monospace type, framed trees, coloured status headers, a coloured banner edge,
     and the group arrows still visible.
  3. Click a task, switch tabs, press Refresh: nothing moves, only colours and type changed.
  4. Ordering (carried from FOUNDATION-05, criterion 4): click a task and watch the banner - it repaints
     with the task's action *before* the detail pane stops saying `loading detail…`.
  5. The column widths now fit their text (the ids were elided before); check they still read as the
     same columns in the same places.

## Risks / unknowns
- A stylesheet cannot reach the native title bar; the DWM call above themes it, and it stays
  Windows' own colour where that call is refused (old builds, other platforms).
- "Cascadia Mono" may be absent on some machines; the font stack falls back to Consolas / DejaVu Sans Mono.
- A stylesheet overrides the native widget look, so hover and focus states are the ones written here.

## Open questions
- (none)
