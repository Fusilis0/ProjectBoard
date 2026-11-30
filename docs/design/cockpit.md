# The cockpit: a local chat client beside a read-only board

Status: designed — COCKPIT-01

## The question

The human wants one window to type the prompt that starts work, watch the chat and task state, answer
the agent's questions with buttons, and choose Worker or Designer (and a model) without a terminal.
The board is deliberately read-only over project state. Which boundary lets it do that without
becoming a second workflow authority?

## Options

- **Keep the board observation-only.** Zero new failure modes, but the human still types every prompt
  in another window and cannot see the chat beside the task. Rejected: it is the problem the human
  asked to remove.
- **Put the control surface in the terminal/drain wrapper.** No new UI, but the human does not use a
  terminal; the wrapper is plumbing for a batch run, not a control room. Rejected.
- **Give the board `aiw` Verify / Accept / Close buttons.** The old action layer. It turns human
  acceptance into a click and makes the board a second workflow authority. Rejected for the same
  reasons as the 2026-10-21 decision.
- **Give the board a local OpenCode chat client.** The board creates/resumes a chat, sends prompts,
  answers the agent's forms, switches agent/model, and interrupts. It never runs `aiw`, never writes
  `.agentic/`, and never records acceptance. Chosen.

## Boundary

The board **may**:

- read `.agentic/` through the kit's `--json` commands, exactly as before;
- discover the local OpenCode service from `OPENCODE_SERVICE_FILE`,
  `$XDG_STATE_HOME/opencode/service.json`, `~/.local/state/opencode/service.json`, or
  `~/.config/opencode/service.json`;
- authenticate to that service with HTTP Basic (`opencode:<password from the service file>`);
- list, create and resume sessions; send prompts; list and answer forms; switch agent and model;
  interrupt a run;
- show the selected task, the session state, the agent, the model, and the agent's pending question.

The board **must not**:

- write `.agentic/`, `TASK.yaml`, a run log, or any other project file, except the Models dialog's
  write of the six agents' `model` strings in `.opencode/opencode.jsonc` (PROJECT_RULES S6);
- run `aiw verify`, `done`, `verdict`, `accept`, `close`, `advance`, `status`, `sync`, or any other
  mutating `aiw` command;
- record acceptance or call `aiw done --said` on the human's behalf;
- log the service password, a prompt body, or another project's task text;
- contact anything except the local OpenCode service.

## Roles, sessions and models

One session per `(project directory, role)`. The role IDs are the project's own OpenCode agents:

| Role | Agent ID | Model source |
|---|---|---|
| Worker | `worker` | the project's `.opencode/opencode.jsonc` (cheap T1 model) |
| Designer | `designer` | the project's `.opencode/opencode.jsonc` (strong T2 model) |

The board writes `metadata: {"projectboard": {"role": "...", "project": "..."}}` when it creates a
session, so it can rediscover the same chat after a restart. It finds an existing session by
`location.directory` + `agent` first and only creates one when the human presses **Start / resume**.

The role box switches between Worker and Designer. The model box shows the current agent model plus
the enabled models the service reports; **Agent default** resets the session with the switch-agent
call. A model override is per session, not a project edit.

## The Chat tab

```
[ Worker v ] [ model v ] [ Start / resume ] [ Refresh status ]   session ses_… · idle · worker
Task: COCKPIT-02 — in_progress (agent)
[ prompt box, Ctrl+Enter sends ]
[ Send ] [ Looks good ] [ Do the open tasks ] [ Explain status ] [ Stop ]
Looks good only prefills. Type more, then it merges and sends.
[ The agent is asking ]
[ Red ] [ Blue ]        (each button's tooltip is the option description)
```

- Poll `active`, `session` and `forms` every 2 s while the tab is visible, on a worker thread.
  Stop polling when the tab is hidden.
- Every failure is a message in the tab; it never takes down the Project or Waiting on me tabs.
- The form renderer handles the real `question` shape: a `string` field with `options` and
  `custom: true`, a `multiselect` field, a plain string/number/boolean field, and a multi-field form.
  Option buttons are the primary interaction; the custom answer box is the escape hatch.

## "Looks good"

- **Empty prompt box:** the button fills the box with `looks good`, focuses it, and does **not**
  send. The human still presses **Send**.
- **Non-empty prompt box:** the button merges `looks good\n\n<the human's text>` and sends it. If the
  text already starts with `looks good`, it sends the text unchanged (no duplicate prefix).
- **Do the open tasks** and **Explain status** use the same prefill/merge rule.
- The board never records acceptance. The worker sees the message and closes with
  `aiw done <ID> --said "<the human's words>"`; provenance stays in the chat.

## Transport, verified against the running service on 2026-11-29

- `GET /api/info` is authenticated with `Authorization: Basic base64("opencode:" + password)`.
  The password lives in the service file; the CLI's `--data` flag is broken, so the board uses
  `urllib` directly.
- `GET /api/session/active` → `{"data": {"ses_…": {"type": "running"}}}`.
- `POST /api/session` `{title, agent, location: {directory}, metadata}` → `{"data": {…}}`.
- `GET /api/session/{id}/form` → `{"data": [{id, sessionID, title, fields: [{key, title, description,
  type: "string", options: [{value, label, description}], custom: true}]}]}`.
- `POST /api/session/{id}/form/{formID}/reply` `{answer: {"q0": "Red"}}` → `204`.
- `POST /api/session/{id}/prompt` `{text, resume: true}`.
- `POST /api/session/{id}/interrupt`; `POST /api/session/{id}/agent` `{agent}`;
  `POST /api/session/{id}/model` `{model: {providerID, id, variant?}}`.
- `GET /api/agent?location[directory]=…` and `GET /api/model?location[directory]=…` supply the
  role agents and the enabled model list.
- `GET /api/session/{id}/message?order=desc&limit=N` → `{"data": [message…], "cursor": {…}}`, newest
  first (`session.message.list`, verified 2026-11-30). The transcript keeps the newest `N` (80 by
  default) and reads them oldest first. A user message is its `text`; an assistant message is its
  `content` parts: `text` parts are the agent's words, `tool` parts are one line each (name, status,
  a short summary of the input or the error). `reasoning` parts and every other message type are
  dropped, and a tool's output body is never kept. The parser is `projectboard.transcript`, Qt-free.
- `GET /api/experimental/usage/limits` is 404 on v2.0.32. Budget shows **unavailable** in v1 rather
  than guessing from local files.

## Models

The Models dialog (COCKPIT-09) chooses the model for the six agents: `worker`, `designer`, `verifier`,
`technical-designer`, `scout` and `scribe`. The choice is written to the project's
`.opencode/opencode.jsonc` and nowhere else (PROJECT_RULES S6, DECISIONS 2026-11-30).

- `projectboard.modelconfig` (Qt-free) reads the six `model` strings and changes them one at a time. A
  change is refused unless the file parses before and after it, the role appears exactly once, and the
  file has not changed since it was read. Everything else keeps its bytes, comments and line endings, and
  the file is replaced atomically.
- The catalog comes from `GET /api/model`: the base-tier price per 1M tokens and the variants. What the
  service runs comes from `GET /api/agent`, subagents included.
- Saving never reloads the service. The dialog compares the saved models with what the service reports;
  if they differ it says so and offers `POST /api/location/reload` as a separate click. That reload
  rebuilds every loaded location and cancels pending forms.

## Failure modes

- **No service file / service down:** the Chat tab is disabled with the reason; the board still
  reads projects.
- **401:** "the local service rejected the token"; the password is never printed.
- **Form reply fails:** keep the form and show the error; do not clear the human's selection.
- **Model switch fails:** keep the previous model and show the error.
- **Duplicate send:** the Send button is disabled while a send is in flight; the box clears only on
  success.
- **No model list:** show the agent's configured model only.
- **Late poll:** a poll result is applied only if it still matches the current project/role/session.

## Out of scope

`aiw` actions or acceptance; a terminal; file attachments; voice; a history browser that pages back past the
newest messages (the transcript shows the latest `N`); token or
cost accounting; multi-window; network beyond localhost; changing the kit from the board; changing
the project's OpenCode config from anywhere but the Models dialog (PROJECT_RULES S6).

## Acceptance

`COCKPIT-02` proves the transport, session discovery, form reply and the looks-good merge with a
fake transport. `COCKPIT-03` proves the prefill/merge/option-button behaviour with a fake control and
the human looks at the running Chat tab. The human says **looks good**; the worker records their
words.
