# SPEC: COCKPIT-02 - Build the local OpenCode chat client

## Goal

A Qt-free `projectboard.control` module that talks to the local OpenCode service, plus tests with a
fake transport. It owns service discovery, Basic auth, session lookup/creation, prompts, forms,
agent/model switching, interrupt, and the looks-good merge. It never runs `aiw` and never writes a
project file.

## Contract

`projectboard.control` exposes:

- `Service(url, password)` and `discover_service() -> Service`. Search order:
  `OPENCODE_SERVICE_FILE`, `$XDG_STATE_HOME/opencode/service.json` (or
  `~/.local/state` when unset), `~/.local/state/opencode/service.json`,
  `~/.config/opencode/service.json`. A file is usable only when it has a non-empty `url` and
  `password`.
- `Control(transport)` where `transport.request(method, path, query=None, body=None)` returns parsed
  JSON or `None`. `HttpTransport(service, timeout=15)` is the real transport.
- `ChatSession`: `id`, `title`, `agent`, `directory`, `updated`, `model`, `metadata`; `role`.
- `Agent`: `id`, `name`, `model_provider`, `model_id`, `model_variant`, `description`.
- `Model`: `provider_id`, `model_id`, `name`, `status`, `enabled`.
- `AskForm` / `FormField` / `FormOption`: `id`, `session_id`, `title`, `fields`; each field has
  `key`, `title`, `description`, `type`, `options`, `custom`, `default`.
- `Control.sessions()`, `session(id)`, `active()`, `agents(directory)`, `models(directory)`,
  `forms(session_id)`, `ensure_session(directory, role)`, `send_prompt(session_id, text)`,
  `interrupt(session_id)`, `reply_form(session_id, form_id, answer)`,
  `set_agent(session_id, agent)`, `set_model(session_id, provider_id, model_id, variant=None)`.
- `merge_looks_good(existing: str) -> str`: empty -> `looks good`; non-empty -> `looks good\n\n<text>`
  unless the text already starts with `looks good` (case-insensitive), in which case it is returned
  unchanged.
- `ControlError`: a readable failure. Its message may name the method, path and status; it must
  never contain the password or a prompt body.
- No Qt import, no `aiw` call, no file write, no network beyond the service URL.

HTTP shapes (verified against the running service on 2026-11-29):

- `POST /api/session` -> `{"data": {...}}`.
- `GET /api/session/active` -> `{"data": {"ses_...": {"type": "running"}}}`.
- `GET /api/session/{id}/form` -> `{"data": [{id, sessionID, title, fields: [...]}]}`; the real
  question field is `type: "string"` with `options` and `custom: true`.
- `POST /api/session/{id}/form/{formID}/reply` `{answer: {key: value}}` -> `204`.
- `POST /api/session/{id}/prompt` `{text, resume: true}`.
- `POST /api/session/{id}/interrupt`; `POST /api/session/{id}/agent` `{agent}`;
  `POST /api/session/{id}/model` `{model: {providerID, id, variant?}}`.

## Acceptance criteria

1. `src/projectboard/control.py` exists, imports no Qt, and exposes the names above.
2. `discover_service` uses the documented search order and produces the Basic header
   `Basic base64("opencode:<password>")`; a test with a temp service file proves the URL and header.
3. `ensure_session` returns an existing session with the same directory and agent without creating;
   otherwise it POSTs `{title, agent, location: {directory}, metadata}` and returns the created
   session. Tests cover both paths.
4. `send_prompt`, `interrupt`, `reply_form`, `set_agent` and `set_model` send the documented JSON
   bodies. Tests cover each.
5. `active()` parses the active map; `forms()` parses the real question shape (including a `string`
   field with `options` and `custom: true`) into typed objects. Tests cover.
6. `merge_looks_good` covers empty, non-empty, and already-prefixed text. Tests cover.
7. HTTP 401/404/500 and network errors raise `ControlError`; the message contains the status/path but
   never the password. Tests cover.
8. `python -m pytest -q tests/test_control.py` is green; the full pipeline is green.

## Out of scope

The Chat tab; real network calls in tests; creating a real session; `aiw` commands; model pricing;
form rendering; packet-level retries.

## Files expected

- src/projectboard/control.py
- tests/test_control.py

## Verification

- Tiers: v0, v1, v2
- Artifact: internal
- Manual (V4): none — the UI is COCKPIT-03.

## Risks / unknowns

- The service file is local and may change while the board runs; `Control.discover()` reads it on
  demand, not at import.
- The `usage/limits` endpoint is 404 on this build; the client must not require it.
- The model list is 48 entries; the client returns all enabled chat models and the UI decides how to
  show them.

## Open questions

- (none)
