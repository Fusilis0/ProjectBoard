# Design notes — ProjectBoard

One file per design topic: `docs/design/<slug>.md`.

A design note is the designer's working record: the question, the options, the decision, what it implies,
and what is explicitly out. The worker reads it before building. `DECISIONS.md` keeps the one-paragraph
decision that constrains future work; this folder keeps the reasoning and the detail.

Name files by outcome, not by date: `board-v5-read-model.md`, `detail-pane-refresh.md`.

When a design note is implemented, leave it in place and add `Status: built — <TASK-ID>` at the top.
Do not delete it; the next chat needs to know why.
