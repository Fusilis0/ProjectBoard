# SPEC: CONFIG-01 - Align the ProjectBoard agent models with the live OpenCode catalog

## Goal

Make the ProjectBoard OpenCode config match the models that actually exist on this machine and keep
the drain wrapper's safety boundary. The verifier and scribe currently point at retired free models,
the technical-designer has no project override, and `external_directory` is still `ask` (which
`--auto` would auto-approve).

## Contract

- `.opencode/opencode.jsonc` stays valid JSONC and keeps the existing worker/designer models.
- The model map becomes:
  - `worker`: `opencode/deepseek-v4.1-flash-free` (unchanged)
  - `designer`: `opencode/beam-free#high` (unchanged)
  - `technical-designer`: `opencode/big-pickle` (added)
  - `verifier`: `opencode/beam-free#high` (was the retired `opencode/glm-5.3-flash-free`)
  - `scout`: `opencode/mimo-v2.6-flash-free` (unchanged)
  - `scribe`: `opencode/flint-40b-free` (was the retired `opencode/longcat-2.5-preview-free`)
- `external_directory` stays a hard `deny` so the drain wrapper's `--auto` cannot approve access
  outside the project.
- No secret, no project state, no `aiw` command, no source code change.

## Acceptance criteria

1. `verifier` is `opencode/beam-free#high`; it is not the worker's model.
2. `scribe` is `opencode/flint-40b-free`.
3. `technical-designer` is `opencode/big-pickle`.
4. `external_directory` is `deny`, with the comment explaining the `--auto` reason.
5. `worker` and `designer` keep their current models.
6. The file parses as JSONC (comments allowed) and no other file changed.
7. The model IDs are present and enabled in the live `/api/model` catalog on 2026-11-30.

## Out of scope

Changing agent prompts or the kit; enabling paid models; changing the source or tests; changing
another project's config.

## Files expected

- .opencode/opencode.jsonc

## Verification

- Tiers: v0, v1, v2
- Artifact: internal
- Manual (V4): review the model map and the `external_directory` deny; say **looks good** if the
  mapping is right.

## Risks / unknowns

- The model catalog can drift again. The free verifier/scribe IDs were checked against the running
  service on 2026-11-30; the kit policy doc records the same mapping.
- The file is outside the source map, so the kit classifies the task as `unknown` and requires a
  human close. That is intentional for a config file that controls which models run autonomously.

## Open questions

- (none)
