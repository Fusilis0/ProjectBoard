# SPEC: COCKPIT-01 - Record the cockpit chat-client boundary and design

## Goal

Record the human's decision that ProjectBoard stays read-only over `.agentic/` and gains one local
OpenCode chat surface: prompts, session status, forms with option buttons, Worker/Designer and model
choice. The result is the decision entry, the design note, the domain invariants, the rule updates,
and the roadmap.

## Contract

The boundary the rest of the cockpit must honour:

- **Allowed:** read `.agentic/` through `aiw ... --json`; discover the local OpenCode service from
  `OPENCODE_SERVICE_FILE`, `$XDG_STATE_HOME/opencode/service.json`,
  `~/.local/state/opencode/service.json`, or `~/.config/opencode/service.json`; authenticate with
  HTTP Basic (`opencode:<password>`); list/create/resume sessions; send prompts; list/answer forms;
  switch agent/model; interrupt; show status.
- **Forbidden:** write `.agentic/` or any project file; run any mutating `aiw` command; record
  acceptance or call `aiw done --said`; log the service password or prompt text; contact anything
  but the local service.
- **"Looks good":** empty prompt box -> prefill `looks good` and do not send; non-empty -> merge
  `looks good\n\n<text>` and send. The board never records acceptance.
- **Roles:** one session per `(project directory, role)`; `worker` and `designer` are the project's
  own agents; the project config chooses their models.

No source code or test change. The design note explains the transport and the failure modes.

## Acceptance criteria

1. `DECISIONS.md` has a 2026-11-29 entry that supersedes the 2026-10-21 observation-only decision for
   the chat surface, preserves the no-`aiw`-write rule, and lists COCKPIT-01/02/03.
2. `docs/design/cockpit.md` exists and states the question, the options, the boundary, the session
   model, the Chat tab, the looks-good rule, the verified transport, the failure modes, and what is
   out of scope.
3. `docs/domains/cockpit.md` exists with numbered invariants C1-C7 and the module contract.
4. `PROJECT_RULES.md` and `AGENTS.md` state the narrowed read-only rule: no `.agentic/` writes, no
   `aiw` writes, local chat control only, no network beyond localhost.
5. `ROADMAP.md` lists COCKPIT-01/02/03, removes the stale in-flight `FOUNDATION-05` line, and marks
   an `aiw` write surface as still "not doing".
6. `git diff --name-only` for the task is within the files listed above; no Python file changes.

## Out of scope

Implementing the control client or the Chat tab; changing the kit; adding a dependency; model
pricing or budget accounting; a terminal; a full transcript viewer.

## Files expected

- DECISIONS.md
- docs/design/cockpit.md
- docs/domains/cockpit.md
- PROJECT_RULES.md
- AGENTS.md
- ROADMAP.md

## Verification

- Tiers: v0, v1, v2
- Artifact: internal
- Manual (V4): none — this is a written decision; the human reviews it in the chat.

## Risks / unknowns

- The service password is a local secret. The design must keep it out of source, tests, logs and the
  UI; `control.py` reads it at runtime.
- Creating an OpenCode session is a change in the chat service, not in project state. The decision
  says so explicitly so a later reviewer does not read it as a write path.
- `GET /api/experimental/usage/limits` is 404 on this build; budget is unavailable in v1 rather than
  guessed from local files.

## Open questions

- (none)
