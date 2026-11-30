# SPEC: CONFIG-02 - Cheapest verified model per tier in the project OpenCode config, and the decision that lets the board write it

## Goal

The human wants the cheapest model that can still do each tier's work. The verified map of
2026-11-30 goes into the project's `.opencode/opencode.jsonc`. The board's Models dialog (COCKPIT-08)
will write that one file, so the rule that forbids the board from writing config changes here first,
with a decision entry.

Prices are per 1M tokens, input / output, from the live `/api/model` catalog on 2026-11-30.

## Contract

- `.opencode/opencode.jsonc`, the `agents` map becomes:
  - `worker`: `opencode/claude-haiku-5-5` (0.10 / 0.50)
  - `designer`: `opencode/claude-haiku-5-5#high` (same price, high reasoning variant)
  - `verifier`: `opencode/gpt-6-luna` (0.10 / 0.50; a different model from the worker, so the review
    shares no blind spots)
  - `technical-designer`: `opencode/muse-ember-1.0` (0.10 / 0.50)
  - `scout`: `opencode/mimo-v2.6-flash-free` (free)
  - `scribe`: `opencode/flint-40b-free` (free)
  - `external_directory` stays `deny` (CONFIG-01); every other permission is unchanged.
  - The tier comment block and the `worker` comment describe this map and its prices. The file stays
    valid JSONC (comments allowed, no trailing commas).
- `DECISIONS.md`: two new entries at the top, dated `2026-11-30`:
  1. **The board may write the project's OpenCode model config, and nothing else.** It supersedes, in
     part, the 2026-11-29 boundary's "no config change" line. The only file is
     `.opencode/opencode.jsonc`, the only field is an agent's `model` string, the write is validated
     before and after, and it happens only on an explicit click in the Models dialog. Alternatives:
     keep the board read-only and have the human edit JSONC by hand (rejected: the human does not use
     a terminal); let the board edit any config (rejected: too wide).
  2. **Cheapest verified model per tier in the project config.** Records the map above, its prices,
     and the reason for each choice. Kit-side note: the kit's global agent files under
     `~/.config/opencode/agents/*.md` and the kit's `docs/05_Model_and_Quota_Policy.md` are outside
     this project. `external_directory: deny` blocks the board's access to them, and this project's
     config overrides them. This entry does not edit them; the kit owner mirrors the map there.
- `PROJECT_RULES.md`: S3 names the one exception ("the Models dialog may write
  `.opencode/opencode.jsonc`; nothing else in another project or in `.agentic/`"), and a new rule S6
  states the write rule (one file, one field, validated, on an explicit click, never `.agentic/`, never
  `aiw`, never acceptance).
- `AGENTS.md`: project rule 1 gets the same exception in one sentence.
- `docs/domains/cockpit.md`: invariant C1 gets the same exception.
- `docs/design/cockpit.md`: the "must not" list and the "Out of scope" line agree with the decision:
  changing the project's OpenCode config from the board is out of scope **except** through the Models
  dialog.

## Acceptance criteria

1. The `agents` map in `.opencode/opencode.jsonc` is exactly the six values above, and the tier comment
   and the `worker` comment match it.
2. `external_directory` is still `deny`, and no other permission entry changed.
3. The file parses as JSONC: a comment-stripped copy is valid JSON. Checked in the build with a
   one-line Python parse, recorded in `LOG.md`.
4. The live catalog (`GET /api/model`, 2026-11-30) lists each of the six model IDs as enabled.
5. The two `DECISIONS.md` entries each have Status, Alternatives considered, Decision, Rationale,
   Consequences and Generated tasks, and the second names the kit-side mapping.
6. `PROJECT_RULES.md` S3 and S6, `AGENTS.md` rule 1, `docs/domains/cockpit.md` C1 and
   `docs/design/cockpit.md` (must-not list and Out of scope) say the same thing about the one
   exception, and none of them permits writing `.agentic/`, running an `aiw` write, or recording
   acceptance.
7. `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .` and
   `python -m mypy src` are green. No code changed.

## Out of scope

Writing the config from the board (COCKPIT-08); editing the kit's agent files or `docs/05`; any new
paid model beyond this map; any permission change; reloading the running service (COCKPIT-08 shows
that as an explicit step).

## Files expected

- .opencode/opencode.jsonc
- DECISIONS.md
- PROJECT_RULES.md
- AGENTS.md
- docs/domains/cockpit.md
- docs/design/cockpit.md

## Verification

- Tiers: v0, v1, v2 (no code changes; they confirm nothing else broke)
- Artifact: internal (config and docs)
- Parse check: strip `//` and `/* */` comments outside strings, then `json.loads` the file; the
  agents map is printed and compared with the six values.

## Risks / unknowns

- Prices and model availability drift. The map is a verified snapshot of 2026-11-30; the Models
  dialog shows live prices so the human can change it.
- The config change takes effect in the running OpenCode service only after a reload; COCKPIT-08 says
  so in the UI. Until then the service may still use the old models.
- CONFIG-01 (in review, awaiting the human's look) set the verifier to `beam-free#high`; this task
  supersedes that model choice. CONFIG-01's `external_directory` deny is kept.

## Open questions

- (none)
