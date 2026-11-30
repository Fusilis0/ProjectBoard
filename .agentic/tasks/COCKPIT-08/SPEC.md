# SPEC: COCKPIT-08 - Models dialog: choose the model for each agent with prices, save to the project config, and say when the service needs a reload

## Goal

The human chooses what each agent costs from the app: a Models button opens a dialog that lists the
enabled models with their base prices per 1M tokens, shows the current choice of the six agents
(`worker`, `designer`, `verifier`, `technical-designer`, `scout`, `scribe`), and saves the changes to the
selected project's `.opencode/opencode.jsonc` through `projectboard.modelconfig`. The write rule is
DECISIONS 2026-11-30 and PROJECT_RULES S6. Saving never reloads the service: the dialog compares what it
saved with what the running service reports, and says so when they differ.

Note: this depends on `CONFIG-03` (the safe writer), which is parked at `needs_design` for a designer
re-open. This task uses the writer as it is in the tree.

## Contract

- `projectboard.models_dialog.ModelsDialog(QDialog)` (new):
  - Constructed with the project name, the project root, the `Control` (or `None`), and
    `synchronous` (for tests). The config is `modelconfig.config_path(root)`.
  - A grid with one row per role: the role name, a model combo, a variant combo and a price label.
    The model combo lists the enabled catalog models (from `control.models`) as
    `Name (id) - price`; the separate price label repeats the price. A price is `free` for a zero
    price, else `$<input> in / $<output> out per 1M` (two decimals). The price stays in the list
    because the human asked to compare free and paid at a glance.
  - The current value of each role comes from the file (`modelconfig.agent_models`). A current model
    missing from the catalog stays in its combo, marked `(not in catalog)`.
  - **Save** is enabled only when a choice differs from the file, the catalog is loaded, and the config
    file exists. It calls `modelconfig.save_models(config, changes)` with `changes` = the differing
    roles' references (`provider/model` plus `#variant` when set). A refusal shows its message in red
    and changes nothing.
  - After a successful save: the dialog reads what the service reports with `control.agent_refs`.
    If every saved role matches, it says the running service reports the saved models. If any role
    differs, it says "Saved. The running OpenCode service still reports the old model for: <roles>.
    Reload its configuration to apply; this cancels pending questions." and shows **Reload service
    config**. The reload button calls `control.reload()` and checks again.
  - With the service off (`control` is `None`) or the catalog unreadable, the dialog says so and Save is
    disabled. With no `.opencode/opencode.jsonc`, it says so and Save is disabled. With an unreadable
    config, it shows the reason and Save is disabled.
  - The dialog never writes anything except through `save_models`, never touches `.agentic/`, never runs
    `aiw`, and never records acceptance.
  - Network calls (`models`, `agent_refs`, `reload`) run on a worker through `QThreadPool`, like the
    Chat tab, and a late result for a closed dialog is dropped.
- `projectboard.app.MainWindow` gets a **Models...** button in the top row next to Refresh. It opens the
  dialog for the selected project. With no project selected it says "Select a project first." in the
  status label. The dialog gets the window's `control` (or `None`).
- `README.md` describes the Models dialog: what it changes, that it writes only the project config, that
  saving does not reload the service, and when the reload is needed.

## Acceptance criteria

1. The dialog lists the enabled models with `free` or the two-decimal per-1M price, from a fake control
   in the test.
2. The six roles show their current values from the file; the designer's `#high` variant is selected
   in its variant combo.
3. Choosing a different model enables Save; Save writes exactly that role's reference to the file
   (checked on a synthetic file in `tmp_path`), and the other roles are unchanged.
4. After a save, a service that still reports the old model shows the reload button and the names of
   the differing roles; clicking it calls `reload()` and the dialog then says the service reports the
   saved models when the fake service now matches.
5. With the service off, the dialog says so and Save is disabled; with no `.opencode/opencode.jsonc`,
   it says so and Save is disabled; with an unreadable config, it shows the reason and Save is disabled.
6. A save that `save_models` refuses (a config made invalid after the dialog opened) shows the refusal
   and leaves the file as it was.
7. The Models button exists; with no project it sets the "Select a project first." message; with a
   project it opens the dialog for that project (checked without a real service).
8. Tests use a fake control, synthetic files in `tmp_path`, offscreen Qt and synchronous jobs: no
   network, no real service, no real project file, no secret, no wall-clock.
9. `README.md` documents the dialog as specified above.
10. `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .` and
    `python -m mypy src` are green.
11. Human V4: open the board, select a project that has `.opencode/opencode.jsonc`, press **Models...**,
    check the models and prices, change one role, press **Save**, and read the message. The human says
    **looks good** if it is clear and matches the file.

## Out of scope

Editing anything but the six agents' model strings; creating a config; the permissions block; a model
for a role that is not one of the six; reloading automatically; writing `.agentic/`; running `aiw`; any
acceptance.

## Files expected

- src/projectboard/models_dialog.py
- src/projectboard/app.py
- tests/test_models_dialog.py
- tests/test_app_smoke.py
- README.md

## Verification

- Tiers: v0, v1, v2
- Artifact: user-visible
- Manual (V4): start `python -m projectboard --root C:\Users\PC\Documents\ARCA9_Projects`, select
  ProjectBoard, press **Models...**, look at the list and prices, and press **Save** after one change.
  Say **looks good** if the list, the prices and the message are right.

## Risks / unknowns

- The dialog's network calls must not block the window; they run on the worker pool like the Chat tab.
- A config change does not reach the running service until it reloads; the dialog must say so, not
  pretend the change is live.
- `app.py` is already long (Q4); this adds one button and one handler and no other structure.

## Open questions

- (none)
