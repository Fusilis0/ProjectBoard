# HANDOFF: FOUNDATION-09

**Task:** Terminal skin for the board: monospace, dark, boxed panels - same layout
**Status:** in_review  |  tier T1  |  type normal  |  verify cycles 3
**Artifact:** user_visible  |  gate on close: human

## Done since last session
- Test harness fix (needed by the skin): the fake board no longer reads a widget from the worker thread. With a style sheet applied, a QLabel read from a QThreadPool worker crashed the process (access violation, reproducible in 9 of 10 runs). The ordering proof is unchanged in substance: the fake blocks inside the detail call and the test reads banner/pane on the GUI thread while the call is in flight, so the window must already show the new task and the loading text. 22 consecutive green runs after the fix. (2026-10-22T13:08:14)
- Correction to the earlier entry: the ordering proof is WEAKER than the FOUNDATION-05 mechanism, not equal to it. The fake blocks inside the detail call and the test reads banner/pane on the GUI thread while the call is in flight, so an app that started the job before painting the banner would still pass. The strong version needs a widget read from the worker thread, which crashes Qt (access violation) once a style sheet is applied; no safe stronger mechanism exists. The ordering burden moves to V4 step 4. (2026-10-22T13:19:16)
- Review round 1 (0 blockers, 2 majors, 7 minors) addressed: the native title bar is kept, the SPEC's out-of-scope line was amended to say so (the human sees it before close) and the DWM call falls back to attribute 19 on older Windows 10; the skin constants are now used by the sheet (no dead constants) and the palette, STATUS_COLORS and THEME sit in one block; the banner edge resets to neutral when the selection is cleared; the fake's finished-counter is lock-guarded. (2026-10-22T13:19:17)
- Dismissed: QTreeWidget branch arrows - they are drawn, visible in the V4 screenshot; column widths (ResizeToContents) - the ids were elided before, the widths changed but no widget moved and the human confirmed the result. (2026-10-22T13:19:17)
- Review round 2: round-1's two majors confirmed resolved. Remaining minors: the startup banner edge is green on the 'Select a task' placeholder - dismissed, the human looked at that window and accepted it; the test comment reworded to match the LOG; the SPEC risk line about the title bar reworded. The reviewer's only blocker was that the last green run predated the fixes - closed by a fresh verify. (2026-10-22T13:24:32)
- verdict pass (2026-10-22T13:24:42)

## Verified
last run: `FOUNDATION-09-20261022-132433.log` (see tail in CONTEXT.md)

## Changed files
- `.agentic/config.yaml`
- `.agentic/quota.log`
- `.agentic/runs/FOUNDATION-01-20261020-003413.log`
- `.agentic/runs/FOUNDATION-01-20261020-004806.log`
- `.agentic/runs/FOUNDATION-01-20261020-005314.log`
- `.agentic/runs/FOUNDATION-01-20261020-005853.log`
- `.agentic/runs/FOUNDATION-01-20261020-151543.log`
- `.agentic/runs/FOUNDATION-01-20261020-153709.log`
- `.agentic/runs/FOUNDATION-01-20261020-154225.log`
- `.agentic/runs/FOUNDATION-01-20261020-154607.log`
- `.agentic/runs/FOUNDATION-01-20261020-155706.log`
- `.agentic/runs/FOUNDATION-02-20261020-220140.log`
- `.agentic/runs/FOUNDATION-02-20261020-221121.log`
- `.agentic/runs/FOUNDATION-02-20261021-000120.log`
- `.agentic/runs/FOUNDATION-02-20261021-000655.log`
- `.agentic/runs/FOUNDATION-02-20261021-000734.log`
- `.agentic/runs/FOUNDATION-03-20261021-004541.log`
- `.agentic/runs/FOUNDATION-03-20261021-004643.log`
- `.agentic/runs/FOUNDATION-03-20261021-004705.log`
- `.agentic/runs/FOUNDATION-03-20261021-005534.log`
- `.agentic/runs/FOUNDATION-03-20261021-010557.log`
- `.agentic/runs/FOUNDATION-03-20261021-010628.log`
- `.agentic/runs/FOUNDATION-04-20261021-141801.log`
- `.agentic/runs/FOUNDATION-05-20261021-164651.log`
- `.agentic/runs/FOUNDATION-05-20261021-164939.log`
- `.agentic/runs/FOUNDATION-05-20261022-030715.log`
- `.agentic/runs/FOUNDATION-05-20261022-030953.log`
- `.agentic/runs/FOUNDATION-05-20261022-031450.log`
- `.agentic/runs/FOUNDATION-05-20261022-031520.log`
- `.agentic/runs/FOUNDATION-09-20261022-125623.log`
- `.agentic/runs/FOUNDATION-09-20261022-130814.log`
- `.agentic/runs/FOUNDATION-09-20261022-132433.log`
- `.agentic/sessions/designer.md`
- `.agentic/sessions/transfer.md`
- `.agentic/sessions/worker.md`
- `.agentic/setup-brief.md`
- `.agentic/tasks/FOUNDATION-01/CONTEXT.md`
- `.agentic/tasks/FOUNDATION-01/EVIDENCE.md`
- `.agentic/tasks/FOUNDATION-01/HANDOFF.md`
- `.agentic/tasks/FOUNDATION-01/LOG.md`
- `.agentic/tasks/FOUNDATION-01/SPEC.md`
- `.agentic/tasks/FOUNDATION-01/TASK.yaml`
- `.agentic/tasks/FOUNDATION-01/transitions.jsonl`
- `.agentic/tasks/FOUNDATION-02/CONTEXT.md`
- `.agentic/tasks/FOUNDATION-02/EVIDENCE.md`
- `.agentic/tasks/FOUNDATION-02/HANDOFF.md`
- `.agentic/tasks/FOUNDATION-02/LOG.md`
- `.agentic/tasks/FOUNDATION-02/SPEC.md`
- `.agentic/tasks/FOUNDATION-02/TASK.yaml`
- `.agentic/tasks/FOUNDATION-02/transitions.jsonl`
- `.agentic/tasks/FOUNDATION-03/CONTEXT.md`
- `.agentic/tasks/FOUNDATION-03/EVIDENCE.md`
- `.agentic/tasks/FOUNDATION-03/LOG.md`
- `.agentic/tasks/FOUNDATION-03/SPEC.md`
- `.agentic/tasks/FOUNDATION-03/TASK.yaml`
- `.agentic/tasks/FOUNDATION-03/transitions.jsonl`
- `.agentic/tasks/FOUNDATION-04/CONTEXT.md`
- `.agentic/tasks/FOUNDATION-04/EVIDENCE.md`
- `.agentic/tasks/FOUNDATION-04/LOG.md`
- `.agentic/tasks/FOUNDATION-04/SPEC.md`
- `.agentic/tasks/FOUNDATION-04/TASK.yaml`
- `.agentic/tasks/FOUNDATION-04/transitions.jsonl`
- `.agentic/tasks/FOUNDATION-05/CONTEXT.md`
- `.agentic/tasks/FOUNDATION-05/EVIDENCE.md`
- `.agentic/tasks/FOUNDATION-05/HANDOFF.md`
- `.agentic/tasks/FOUNDATION-05/LOG.md`
- `.agentic/tasks/FOUNDATION-05/SPEC.md`
- `.agentic/tasks/FOUNDATION-05/TASK.yaml`
- `.agentic/tasks/FOUNDATION-05/transitions.jsonl`
- `.agentic/tasks/FOUNDATION-06/CONTEXT.md`
- `.agentic/tasks/FOUNDATION-06/EVIDENCE.md`
- `.agentic/tasks/FOUNDATION-06/LOG.md`
- `.agentic/tasks/FOUNDATION-06/SPEC.md`
- `.agentic/tasks/FOUNDATION-06/TASK.yaml`
- `.agentic/tasks/FOUNDATION-06/transitions.jsonl`
- `.agentic/tasks/FOUNDATION-07/CONTEXT.md`
- `.agentic/tasks/FOUNDATION-07/EVIDENCE.md`
- `.agentic/tasks/FOUNDATION-07/LOG.md`
- `.agentic/tasks/FOUNDATION-07/SPEC.md`
- `.agentic/tasks/FOUNDATION-07/TASK.yaml`
- `.agentic/tasks/FOUNDATION-07/transitions.jsonl`
- `.agentic/tasks/FOUNDATION-08/CONTEXT.md`
- `.agentic/tasks/FOUNDATION-08/EVIDENCE.md`
- `.agentic/tasks/FOUNDATION-08/LOG.md`
- `.agentic/tasks/FOUNDATION-08/SPEC.md`
- `.agentic/tasks/FOUNDATION-08/TASK.yaml`
- `.agentic/tasks/FOUNDATION-08/transitions.jsonl`
- `.agentic/tasks/FOUNDATION-09/CONTEXT.md`
- `.agentic/tasks/FOUNDATION-09/EVIDENCE.md`
- `.agentic/tasks/FOUNDATION-09/LOG.md`
- `.agentic/tasks/FOUNDATION-09/SPEC.md`
- `.agentic/tasks/FOUNDATION-09/TASK.yaml`
- `.agentic/tasks/FOUNDATION-09/transitions.jsonl`
- `.opencode/opencode.jsonc`
- `AGENTS.md`
- `BRIEF.md`
- `DECISIONS.md`
- `PROJECT_RULES.md`
- `ROADMAP.md`
- `docs/design/README.md`
- `docs/domains/README.md`
- `docs/domains/foundation.md`
- `projectboard.ico`
- `pyproject.toml`
- `src/projectboard/__init__.py`
- `src/projectboard/__main__.py`
- `src/projectboard/__pycache__/__init__.cpython-311.pyc`
- `src/projectboard/__pycache__/__main__.cpython-311.pyc`
- `src/projectboard/__pycache__/app.cpython-311.pyc`
- `src/projectboard/__pycache__/model.cpython-311.pyc`
- `src/projectboard/__pycache__/spike.cpython-311.pyc`
- `src/projectboard/app.py`
- `src/projectboard/model.py`
- `tests/__pycache__/test_app_smoke.cpython-311-pytest-9.1.1.pyc`
- `tests/__pycache__/test_model.cpython-311-pytest-9.1.1.pyc`
- `tests/__pycache__/test_spike.cpython-311-pytest-9.1.1.pyc`
- `tests/test_app_smoke.py`
- `tests/test_model.py`

## Next single action
ask the human to look, then aiw done FOUNDATION-09 --said "<their own words>"

## Open questions
- (none)

## Continue (agent only - never show this block to the human)
```
aiw show FOUNDATION-09
aiw ctx FOUNDATION-09
aiw next
```

## Dead ends / do not retry
- (none recorded)

> (152 lines - trim this. A handoff is a reload, not a summary.)
