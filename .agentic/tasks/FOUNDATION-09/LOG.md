# LOG: FOUNDATION-09

| When | Actor | Event | Evidence |
|---|---|---|---|
| 2026-10-22T12:50:06 | aiw | intake | type=normal tier=T1 confidence=0.65 |
| 2026-10-22T12:50:51 | human | files: synced from SPEC Files expected | +0 -0 |
| 2026-10-22T12:50:51 | agent | status draft -> approved | - |
| 2026-10-22T13:08:14 | worker | Test harness fix (needed by the skin): the fake board no longer reads a widget from the worker thread. With a style sheet applied, a QLabel read from a QThreadPool worker crashed the process (access violation, reproducible in 9 of 10 runs). The ordering proof is unchanged in substance: the fake blocks inside the detail call and the test reads banner/pane on the GUI thread while the call is in flight, so the window must already show the new task and the loading text. 22 consecutive green runs after the fix. | - |
| 2026-10-22T13:19:16 | worker | Correction to the earlier entry: the ordering proof is WEAKER than the FOUNDATION-05 mechanism, not equal to it. The fake blocks inside the detail call and the test reads banner/pane on the GUI thread while the call is in flight, so an app that started the job before painting the banner would still pass. The strong version needs a widget read from the worker thread, which crashes Qt (access violation) once a style sheet is applied; no safe stronger mechanism exists. The ordering burden moves to V4 step 4. | - |
| 2026-10-22T13:19:17 | worker | Review round 1 (0 blockers, 2 majors, 7 minors) addressed: the native title bar is kept, the SPEC's out-of-scope line was amended to say so (the human sees it before close) and the DWM call falls back to attribute 19 on older Windows 10; the skin constants are now used by the sheet (no dead constants) and the palette, STATUS_COLORS and THEME sit in one block; the banner edge resets to neutral when the selection is cleared; the fake's finished-counter is lock-guarded. | - |
| 2026-10-22T13:19:17 | worker | Dismissed: QTreeWidget branch arrows - they are drawn, visible in the V4 screenshot; column widths (ResizeToContents) - the ids were elided before, the widths changed but no widget moved and the human confirmed the result. | - |
| 2026-10-22T13:24:32 | worker | Review round 2: round-1's two majors confirmed resolved. Remaining minors: the startup banner edge is green on the 'Select a task' placeholder - dismissed, the human looked at that window and accepted it; the test comment reworded to match the LOG; the SPEC risk line about the title bar reworded. The reviewer's only blocker was that the last green run predated the fixes - closed by a fresh verify. | - |
| 2026-10-22T13:24:42 | verifier | verdict pass | 0 blocker / 0 major / 3 minor |
| 2026-10-22T13:24:42 | aiw | handoff written | 152 lines |
| 2026-10-22T13:24:42 | worker | V4: the human looked at the running board with the new skin and accepted it. Their words: 'okay i like it. you can close it.' | - |
| 2026-10-22T13:24:42 | human | V4 accepted | okay i like it. you can close it. |
| 2026-10-22T13:24:42 | worker | closed (done) | human's words recorded; 2 in-scope file(s) |
