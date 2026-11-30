# SPEC: CONFIG-03 - Models config: read and safely write the six agents' model strings in .opencode/opencode.jsonc; catalog prices and variants

## Goal

The Models dialog (COCKPIT-08) needs three things this slice provides: read the six agents' model
strings from the project's `.opencode/opencode.jsonc`; change one agent's model string safely (validated
before and after, comments kept, written atomically, refused if the file changed meanwhile); and read
what the service reports for each agent, the catalog prices and the variants, and reload the service
on an explicit request. The write rule is decided in DECISIONS 2026-11-30 and PROJECT_RULES S6. This
slice writes only through `save_models` and only the `model` strings of the six roles.

## Contract

- `projectboard.modelconfig` (new, Qt-free, no network):
  - `AGENT_ROLES = ("worker", "designer", "verifier", "technical-designer", "scout", "scribe")`.
  - `ConfigError(Exception)`: a readable reason for a refusal.
  - `config_path(project_root: Path) -> Path`: `<root>/.opencode/opencode.jsonc`.
  - `strip_jsonc(text: str) -> str`: removes `//` and `/* */` comments outside strings.
  - `parse_config(text: str) -> dict[str, Any]`: JSON after stripping; raises `ConfigError` when the text
    is not JSON or has no `agents` object.
  - `agent_models(text: str) -> dict[str, str]`: the `model` string of each role present.
  - `apply_models(text: str, changes: Mapping[str, str]) -> str`: replaces the `model` string of each
    changed role (a role must appear exactly once as `"<role>": { "model": "..." }`), keeps every other
    byte, and returns the new text. It validates before (`agent_models` of the input) and after (the
    result must equal the old map with the changes applied); a failure raises `ConfigError`.
  - `save_models(path: Path, changes: Mapping[str, str]) -> str`: reads the file as bytes, applies the
    changes, re-reads the file and refuses with `ConfigError` if it changed in between, then writes the
    new bytes to a temporary file in the same folder and replaces the original with `os.replace`. It
    returns the new text. A missing file raises `ConfigError("this project has no .opencode/opencode.jsonc")`.
    The temporary file is removed on failure.
  - `live_mismatch(saved: Mapping[str, str], live: Mapping[str, str]) -> list[str]`: the roles, in
    `AGENT_ROLES` order, whose saved model differs from the live one (a role missing from `live` counts).
- `projectboard.control.Control` (existing class, additive):
  - `agent_refs(directory: str) -> dict[str, str]`: `GET /api/agent?location[directory]=…`, every row
    (primary and subagent) with its `provider/model[#variant]` reference; rows without a model are left
    out.
  - `reload() -> None`: `POST /api/location/reload` (204). Its side effect is documented in the
    docstring: it rebuilds every loaded location and cancels pending forms.
  - `Model` gains `cost_input: float = 0.0` and `cost_output: float = 0.0` (USD per 1M tokens, the base
    tier, not a context tier), and `variants: tuple[str, ...] = ()` (variant IDs such as `high`). A
    `cost` that is an object or a list is read the same way; a free model has zeros.
- `docs/design/cockpit.md` gets a short "Models" section: the six roles, the one write, the validation,
  the reload as an explicit step, and the service endpoints used (`GET /api/model`, `GET /api/agent`,
  `POST /api/location/reload`).

## Acceptance criteria

1. `strip_jsonc` keeps `//` inside a string (`"https://x"`), removes `//` and `/* */` comments outside
   strings, and leaves a file with only comments and braces valid after stripping.
2. `agent_models` returns the six roles of the project file with their model strings, and omits a role
   that is absent.
3. `apply_models` changes exactly the named role's string, keeps every comment and every other byte,
   and the other five roles come back unchanged. A role that appears zero or twice raises `ConfigError`.
4. `apply_models` refuses a change that would not validate (for example a non-JSON input) and returns
   nothing.
5. `save_models` writes the change to a file in `tmp_path` (never the real project file), leaves no
   temporary file behind, and keeps CRLF or LF line endings as they were.
6. `save_models` refuses, and writes nothing, when the file changed between the read and the write.
7. `save_models` on a missing file raises `ConfigError` with the reason; nothing is created.
8. `live_mismatch` lists exactly the roles whose live model differs, and a role missing from `live`.
9. `Control.agent_refs` returns subagent references too (the verifier, scout and scribe are subagents)
   and skips a row without a model; `Control.reload` sends `POST /api/location/reload` with no body.
10. `Model` cost and variants are read from a cost object and from a cost list (base tier, no `tier`
    key), and a free model has zero prices.
11. `projectboard.modelconfig` imports no Qt, no network module, and nothing that touches `.agentic/`
    (a test checks the source).
12. Tests use synthetic text in `tmp_path` and fake transports only: no real project file, no socket,
    no real service, no secret, no wall-clock.
13. `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .` and
    `python -m mypy src` are green.

## Out of scope

The dialog and its button (COCKPIT-08); editing any key other than an agent's `model`; creating a
missing config; the permissions block; writing `.agentic/`, running `aiw`, or any acceptance.

## Files expected

- src/projectboard/modelconfig.py
- src/projectboard/control.py
- tests/test_modelconfig.py
- tests/test_control.py
- docs/design/cockpit.md

## Verification

- Tiers: v0, v1, v2
- Artifact: internal (no visible result; the dialog that uses it is COCKPIT-08)

## Risks / unknowns

- A regular expression that edits JSON text can match the wrong line if the file's layout changes; the
  "exactly one" rule and the after-validation make that a refusal, not a silent edit.
- `POST /api/location/reload` cancels pending forms in the running service. It is called only from an
  explicit human click (COCKPIT-08) and never from this module.

## Open questions

- (none)
