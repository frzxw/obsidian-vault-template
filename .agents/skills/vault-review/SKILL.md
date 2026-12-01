---
name: vault-review
description: Run the review ladder: weekly, monthly, quarterly, and annual reviews. Use on the review routines and when the owner asks for a review. Covers creating the review note from the right template, working it with queries, and the decision revisit scan.
---

# Vault review

Routines served: `weekly-review`, `monthly-review`, `quarterly-review`, `annual-review`, `decision-revisit-scan`.

## Pick the period

- Weekly: file `Calendar/Weekly/YYYY-MM-DD.md` dated the Sunday that
  closes the week, from the `weekly-review` template.
- Monthly: `Calendar/Monthly/YYYY-MM-DD.md` dated the last day of the
  month, from the `review` template with `period: monthly`.
- Quarterly and annual: same pattern in `Calendar/Quarterly/` and
  `Calendar/Yearly/`, with `period: quarterly` or `annual`.

## Work the review

1. Run the hygiene queries in `System/Queries.md` first: inbox aging,
   waiting features, stale areas, follow-ups due. The review works from
   query results, not from memory of the period.
2. Weekly: complete the template checklist as written. Every active
   project must end the review holding a next action; a project without
   one gets a task created or a note in the review explaining why it is
   paused.
3. Monthly and up: fill the four sections of the `review` template.
   Goals are checked against the `measure` in their frontmatter. Areas
   are checked against the standard in their note.
4. Decision revisit scan: list decisions whose `revisit-date` has passed
   (query in `System/Queries.md`). For each, either confirm it still
   stands (push `revisit-date` forward and say why in the review) or
   reopen it as a new decision that supersedes the old one.
5. Someday list: promote, keep, or drop every `status: someday` idea.
   Dropping is a decision the review records in one line each.

## Close

Rewrite `NEXT SESSION PROMPT.md` with the review's carry-forward items,
log the review in `System/Log.md`, run the linter, and commit.

## Rules

- A review reports what the queries and notes show. It does not grade
  the owner, invent progress, or fill a quiet period with commentary.
- An empty section is a finding. Write "none" and move on.
