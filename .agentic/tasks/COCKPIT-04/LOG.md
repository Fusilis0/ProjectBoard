# LOG: COCKPIT-04

| When | Actor | Event | Evidence |
|---|---|---|---|
| 2026-11-30T12:53:31 | aiw | intake | type=normal tier=T1 confidence=0.65 |
| 2026-11-30T12:54:03 | human | files: synced from SPEC Files expected | +0 -0 |
| 2026-11-30T12:54:03 | agent | status draft -> approved | - |
| 2026-11-30T13:28:08 | verifier | verdict fail | 1 blocker / 1 major / 0 minor |
| 2026-11-30T13:28:08 | agent | status in_review -> needs_design | verify cycle limit (3) reached; verifier cycle 3 fail: stale model list after a project switch, no catalog retry on Start / resume |
