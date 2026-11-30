# SPEC: COCKPIT-03 - Build the Chat tab with prompts, status and option buttons

## Goal

A Chat tab in the running ProjectBoard: choose Worker or Designer, start or resume the chat, see the
session/task/model state, type a prompt, use prompt buttons with explanations, answer the agent's
question with option buttons, and stop a run. The "Looks good" button prefills when the box is empty
and merges/sends when the human has typed something. The board never records acceptance.

## Contract

- `projectboard.cockpit.CockpitPanel(QWidget)` takes `control` (a `Control` or `None`),
  `project_provider`, and `task_provider`. It may call only `control`; it must not read `.agentic/`
  or build an `aiw` command.
- `projectboard.app.MainWindow(board, refresh=True, control=None)` adds the Chat tab at index 2.
  Existing Project and Waiting on me tabs and their tests keep working. `control=None` means the
  tab is disabled with a reason and the rest of the board works.
- `projectboard.__main__` discovers `Control` and passes it; a discovery failure must not stop the
  board. The reason is shown in the Chat tab.
- Buttons:
  - **Send**: sends the non-empty prompt via `send_prompt`; clears the box only on success.
  - **Looks good**: empty -> set the box to `looks good`, focus it, send nothing; non-empty -> send
    `merge_looks_good(text)`.
  - **Do the open tasks**: empty -> prefill `do the open tasks`; non-empty -> send
    `do the open tasks\n\n<text>`.
  - **Explain status**: empty -> prefill `explain the current state and what is waiting on me`;
    non-empty -> send `explain the current state and what is waiting on me\n\n<text>`.
  - **Stop**: `interrupt(session_id)`.
  - **Refresh status**: poll `active`, `session`, `forms`.
- The agent question renderer:
  - A `string` field with `options` gets one button per option; the label is `label`, the tooltip is
    `description`; clicking sends `{answer: {key: value}}`.
  - A `string` field with `custom: true` also gets a text input and an **Answer** button.
  - A `multiselect` field gets checkboxes and one **Answer** button sending the selected array.
  - A field without options gets a text input and an **Answer** button; a `boolean` gets Yes/No.
  - A multi-field form gets one **Answer** button that collects all fields.
- Session:
  - One session per project+role. The role box switches Worker/Designer.
  - **Start / resume** calls `ensure_session`; merely switching project/role only discovers, never
    creates.
  - The model box shows the current agent model and the enabled models; changing it calls
    `set_model`; **Agent default** calls `set_agent`.
- Status: session id, running/idle, agent, model, selected task and its waiting side. Poll every 2 s
  while visible on a worker thread; stop when hidden; a late result is dropped if the context moved.
- The board never runs `aiw` write commands; "Looks good" never calls `aiw done`.

## Acceptance criteria

1. The running board has a Chat tab; the Project and Waiting on me tabs still work; the existing
   tests pass.
2. With a fake control, empty **Looks good** fills `looks good` and sends nothing; with text, it
   sends the merged text exactly once.
3. **Send** sends the typed text; **Stop** calls `interrupt`; **Refresh status** polls; the fake
   control records each call.
4. The question form renders one button per option with the option description as its tooltip;
   clicking sends `{answer: {key: value}}`; the form disappears after the next poll.
5. The role box switches Worker/Designer and discovers the matching session; **Start / resume**
   creates only on click.
6. The model box lists the current agent model and the enabled models; changing it calls `set_model`;
   **Agent default** calls `set_agent`.
7. A missing service/control shows a disabled Chat tab with the reason; the Project tab still works.
8. `README.md` documents the Chat tab, the boundary, and the looks-good rule.
9. `python -m pytest -q` is green; the human looks at the running Chat tab and says **looks good**
   (V4).

## Out of scope

`aiw` actions or acceptance; a terminal; attachments; voice; a full transcript view; token/cost
accounting; multi-window; network beyond localhost; changing the kit.

## Files expected

- src/projectboard/cockpit.py
- src/projectboard/app.py
- src/projectboard/__main__.py
- tests/test_cockpit.py
- tests/test_app_smoke.py
- README.md

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
- Manual (V4): start `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects`, open the
  Chat tab, see Worker/Designer, the prompt box, the prompt buttons, and (when the agent asks) the
  option buttons. Say **looks good** if it is right.

## Risks / unknowns

- The local service may be down; the tab must show a clear disabled state, not crash.
- The form schema may grow new field types; unknown types render as a text input.
- Polling must not block the GUI; use the same worker-thread pattern as the detail pane.
- The model list is long; type-ahead or a scrollable combo is acceptable for v1.

## Open questions

- (none)
