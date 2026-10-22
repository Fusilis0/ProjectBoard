# HANDOFF: FOUNDATION-05

**Task:** Detail pane loads off the GUI thread with a refresh-scoped cache so selecting a task never freezes
**Status:** in_review  |  tier T1  |  type normal  |  verify cycles 6
**Artifact:** user_visible  |  gate on close: human

## Done since last session
- status in_review -> in_progress (2026-10-21T22:47:52)
- route -> T1 (2026-10-22T00:44:32)
- verdict fail (2026-10-22T03:12:09)
- verdict pass (2026-10-22T03:19:57)
- Q4 deferral (accepted by review): tests/test_app_smoke.py is 511 lines, over the 400-line file cap. The fix is a new test module, outside this task's frozen files:. Split the FOUNDATION-04 refresh tests out (or move the SlowBoard/CachingBoard/pump/drain harness) with the next task that touches tests. (2026-10-22T03:20:08)
- Three review rounds: (1) memo survived a contested refresh -> generation-gated store; (2) tab switch stranded the pane -> reconcile the visible tree's selection on tab/project change, strict _apply_detail, emit guarded against a destroyed window. Verdict pass, 0 major, 12/12 criteria. (2026-10-22T03:20:08)

## Verified
last run: `FOUNDATION-05-20261022-031520.log` (see tail in CONTEXT.md)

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
- `.opencode/opencode.jsonc`
- `AGENTS.md`
- `BRIEF.md`
- `DECISIONS.md`
- `PROJECT_RULES.md`
- `ROADMAP.md`
- `docs/design/README.md`
- `docs/domains/README.md`
- `docs/domains/foundation.md`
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
ask the human to look, then aiw done FOUNDATION-05 --said "<their own words>"

## Open questions
- (none)

## Continue (agent only - never show this block to the human)
```
aiw show FOUNDATION-05
aiw ctx FOUNDATION-05
aiw next
```

## Dead ends / do not retry
- (none recorded)

> (141 lines - trim this. A handoff is a reload, not a summary.)
