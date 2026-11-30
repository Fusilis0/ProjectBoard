# SPEC: COCKPIT-04 - Load the model list for the selected role

## Goal

With role = Designer the Chat tab's model box offers only "Agent default". The model catalog (the
role agents and the enabled models) is loaded only by **Start / resume**, so a chat that is found by
polling, or a role switch, never gets the list for its role. Load the catalog whenever a session is
found or the role changes, so the Designer role can switch models the same way Worker can.

Diagnosis, reproduced on 2026-11-30 against the running service (read-only): switching the role to
Designer finds the existing designer session and enables the box, but the box holds only "Agent
default". The "disabled" state the human saw is the no-session case (no designer chat discovered yet);
it stays disabled and says so.

## Contract

- `projectboard.cockpit.CockpitPanel` loads the catalog (`control.agents(directory)` and
  `control.models(directory)`) on a worker, through the same job pattern as **Start / resume**. The
  catalog is loaded once per project directory, on the first poll that finds a session; a role switch
  repopulates the box from the loaded catalog without another call.
- The model box lists for the **selected role**: "Agent default", then the role's agent model
  (marked "(agent)"), then the enabled models. A poll never repopulates the box, so a selection the
  human made is not reset every 2 s.
- The model box is enabled when a chat session for the selected role exists, and disabled while none
  exists (the state line already says "No designer chat yet - Start / resume").
- If the catalog call fails, the box keeps "Agent default", the message says
  "model list unavailable: <reason>", and the next **Start / resume** retries. No retry loop on poll.
- Choosing a model calls `set_model` on that role's session; "Agent default" calls `set_agent`.
- No change to `control.py`, `app.py`, `model.py` or the kit.

## Acceptance criteria

1. A designer session found by polling (no Start / resume click) gives the designer role its agent
   entry and the enabled models, and the box is enabled.
2. Switching the role from Worker to Designer repopulates the box with the designer entries; switching
   back restores the worker entries.
3. With role = Designer, choosing an enabled model calls `set_model` on the designer session. This is
   the regression test for the reported bug.
4. A role with no session keeps the model box disabled.
5. A poll does not reset the box: a selection made by the human survives the next poll.
6. A failing catalog call shows "model list unavailable" in the Chat tab and does not crash.
7. Tests use the fake control only: no network, no real service, no wall-clock.
8. `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .` and
   `python -m mypy src` are green.
9. Human V4: open the Chat tab, choose Designer, open the Model box, see the designer and enabled
   models, and choose one. The human says **looks good**.

## Out of scope

The transcript pane; the Models dialog; any config write; changing session discovery; changing
`control.py`; changing the kit.

## Files expected

- src/projectboard/cockpit.py
- tests/test_cockpit.py

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
- Manual (V4): start `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects`, open the
  Chat tab, switch the role to Designer, and open the Model box. Say **looks good** if the designer
  entries and the enabled models are listed and a model can be chosen.

## Risks / unknowns

- The catalog is a second service call on discovery; it runs off the GUI thread like every other call.
- A catalog result that arrives after the project changed must not fill the wrong project's list.

## Open questions

- (none)
