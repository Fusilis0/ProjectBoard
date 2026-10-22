# SPEC: FOUNDATION-02 - Docs cleanup: replace kit template text in AGENTS/PROJECT_RULES/ROADMAP/DECISIONS and record the Phase 0 verdict (GUI earned) plus the pending work

## Goal

The project's four control files still carry the kit's placeholder markers and template examples
(`AUTH-01`, the worked `DECISIONS.md` examples), and nothing on disk records what `FOUNDATION-01`
decided. After this task a reader — human or model — gets the truth from the files alone: what
ProjectBoard is, what its invariants are, what the Phase 0 verdict was, and what the next pieces of
work are, each traceable to a decision. No code changes.

## Contract

- No contract change. `aiw` does not parse these files structurally; it only concatenates
  `PROJECT_RULES.md` and the task's domain doc into `CONTEXT.md`, so the wording is read by every
  later agent and must be short and true.
- Every existing rule ID (`S1`–`S5`, `A1`–`A6`, `Q1`–`Q5`, `D1`–`D5`, `P1`–`P4`, `T1`–`T5`,
  `DD1`–`DD6`, `E1`–`E5`) keeps its number and section. No rule is added, removed or renumbered.
- `AGENTS.md` keeps the loop, roles, hard rules, commands and state sections verbatim; only the
  identity sentence changes. `ROADMAP.md` and `DECISIONS.md` keep their kit-defined header and entry
  format.
- The Phase 0 verdict is quoted, not paraphrased: outcome **(b) "GUI earned"**, as entered by the
  human at `2026-10-20T14:09:50` in `.agentic/tasks/FOUNDATION-01/LOG.md`.

## Acceptance criteria

1. No placeholder marker (the kit's angle-bracket EDIT token) remains in `AGENTS.md`, `PROJECT_RULES.md`, `ROADMAP.md`, `DECISIONS.md` or
   `docs/domains/foundation.md`. *(evidence: a case-insensitive search for the EDIT token over the five files
   returns nothing.)*
2. `AGENTS.md`'s opening paragraph is one sentence that names ProjectBoard as a local, read-only
   dashboard over the workflow state of one or more projects, states it is written in Python, and
   states the one thing it must never do: write project state or substitute for a human gate. Every
   other line of `AGENTS.md` is unchanged. *(evidence: diff of `AGENTS.md` touches only the identity
   paragraph.)*
3. `PROJECT_RULES.md` keeps all 41 rule IDs and their sections, and every placeholder is replaced by
   a project-specific statement consistent with the accepted entries in `DECISIONS.md`. In
   particular: source roots are `src/**` and `tests/**` (S1); the read-only invariant is explicit —
   no task, at any phase, writes another project's files, and from Phase 3 the only write path is
   `aiw` with `cwd=<project>` (A1/A3); the kit's `--json` output is the contract the board consumes,
   so no code here parses `TASK.yaml` (A1, decided 2026-10-19); generated files are `.agentic/runs/**`,
   `CONTEXT.md`, `HANDOFF.md` and `EVIDENCE.md` (A5); secrets and the project root come from
   environment/config, never source (D2/Q3); V4 steps live in each SPEC because the inherited
   profile's acceptance list is another project's (DD3). *(evidence: reading the file against
   `DECISIONS.md`; no placeholder token; IDs unchanged by count and name.)*
4. `ROADMAP.md` contains no auth-template items (`AUTH-01`…`AUTH-04`, OAuth, password reset, admin
   impersonation). Its themes, Now, Next and Later sections describe this project: the Phase 2
   read-only board, the kit's `--json` contract task as its prerequisite, the open GUI stack decision,
   deletion of the Phase 0 spike code once Phase 2 supersedes it, the unpersisted-verifier-findings
   (`REVIEW.md`) kit item, and Phase 3 actions marked later. Every line is one item,
   `<ID or slug> — <outcome>`; no state is stored there. *(evidence: reading the file; grep for
   `AUTH-` returns nothing.)*
5. `DECISIONS.md` no longer contains either template entry (the worked example headed
   "Stack for the board: deferred to the spike verdict" carries a note saying it is the kit template,
   and the bottom entry headed "Session storage: httpOnly cookie vs localStorage" belongs to another
   project). It gains exactly one new entry dated 2026-10-20, in the file's own format, which
   records: the Phase 0 verdict (b) "GUI earned" and what was observed; that the spike's throwaway
   code is deleted by the Phase 2 task that supersedes it, not by this task (deleting it now would
   leave V2 with nothing to run); that the GUI stack decision and the kit `--json` contract task are
   the two open prerequisites for Phase 2; and that the template text is now cleaned up. The seven
   accepted decisions from 2026-10-19 remain intact and unedited. *(evidence: reading the file;
   entry count and headings; the verdict sentence is present; no template note remains.)*
6. `docs/domains/foundation.md` exists, is short (≤ 40 lines), and states the invariants a later
   agent needs for this domain: read-only; `next_action` is owned by the kit and never re-derived
   here; no direct `TASK.yaml` parsing once `--json` exists; `in_review` means waiting on the human.
   *(evidence: reading the file.)*
7. The change touches only the five files in `## Files expected`; no code, tests, `.agentic/**`
   configuration or `docs/domains/README.md` changes. `pytest -q` still reports the existing 21
   passing tests, so V0–V2 stay green for the reason they were green before. *(evidence: `git status
   --porcelain` plus the run log.)*

## Out of scope

- Deleting `src/projectboard/spike.py` or `tests/test_spike.py`. It was meant to be thrown away after
  the verdict, but deleting it now leaves `pytest` with nothing to collect (exit 5) and V2 red; the
  Phase 2 task that replaces it deletes it, and the new `DECISIONS.md` entry says so.
- Choosing the GUI stack (PySide6 vs local web page). That is a human decision and its own
  `DECISIONS.md` entry; Phase 2 cannot start before it.
- Adding `--json` to the kit. That is a `type: contract` task against
  `C:\Users\PC\Desktop\Agentic Workflow Kit\tools\aiw.py`, a shared human-owned file, not this repo.
- Any code, test, dependency or `pyproject.toml` change.
- Rewriting `docs/domains/README.md`, `BRIEF.md` or the SPECs of other tasks.
- Editing `.agentic/config.yaml` (human-owned, rule 3 everywhere).
- Recording anything as `done` on the human's behalf.

## Files expected

- `AGENTS.md`
- `PROJECT_RULES.md`
- `ROADMAP.md`
- `DECISIONS.md`
- `docs/domains/foundation.md` (new)

## Verification

- Tiers: v0, v1, v2
- Artifact: internal (the `files:` list classifies as `docs`, so `close=auto`; no V4 gate)
- Manual (V4): none — this is prose, and the verifier can check every criterion by reading. The human
  still reads the diff before it is merged.

## Risks / unknowns

- `PROJECT_RULES.md` is copied into every future `CONTEXT.md`, so a wrong invariant propagates. Keep
  additions terse and tie each one to an existing decision rather than inventing policy.
- The layering rule (A2) must stay stack-neutral until the GUI stack is chosen; naming widgets or a
  web framework now would pre-empt the human's decision. It should say only that view code renders a
  read model and never reads workflow files itself.
- Removing the two template `DECISIONS.md` entries must not touch the seven accepted 2026-10-19
  entries: the roadmap and future tasks cite them.
- The roadmap is direction, not commitment. Do not create tasks from it here, and do not imply the
  kit `--json` work is scheduled in this repo.
- A docs-only task produces no behaviour change, so its evidence is inspection, not tests. The risk is
  a green pipeline proving nothing about the prose; the acceptance criteria are written to be checked
  line by line for that reason.

## Open questions

- (none)
