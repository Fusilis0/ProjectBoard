# Project onboarding brief

Paste this into the `architect` agent in the OpenCode desktop app (or run `/design` with it).
Read `docs/02_System_Prompt_Pack.md` for the full generator prompt if you want the long form.

## What this project is
Local read-only dashboard visualising aiw task state across projects: status board per project, a cross-project 'waiting on me' inbox, each task's exact next action command, SPEC/RUN/LOG detail, and the roadmap. No agentic behaviour.

## Stack
desktop-python

## Generate, in this order
1. `PROJECT_RULES.md` - the invariants that are true for THIS project only. Numbered, one line of
   rationale each. Delete anything generic.
2. `docs/domains/<name>.md` for each domain that will hold more than one task.
3. `ROADMAP.md` - Now / Next / Later / Not doing, one line per item.
4. `.agentic/config.yaml` - confirm the verify commands and thresholds match reality.
5. `DECISIONS.md` - add the decisions you are implicitly making right now, so they stop being implicit.
6. Two example `SPEC.md` files for the first tasks on the roadmap.

## Then stop
Do not write application code. The next step is `/finalize`, then one task at a time.
