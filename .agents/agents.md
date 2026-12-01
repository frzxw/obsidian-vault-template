# Agent roster

Four roles keep this vault running. A role is a set of responsibilities
with named routines and skills, not a separate program. One AI agent can
hold all four roles; on a multi-agent setup the roles are how the work is
divided without overlap.

Every role works under the same limits, from `System/conventions.md`
sections 11 and 12: no deleting owner content, no archiving without
asking, no folder reorganization without asking, no secrets in notes, and
a stop on any sync conflict. The product ID used in `System/Agents.md`
and in `generated` properties stays the agent's own (`agent:Muse`,
`agent:codex`, and so on); the role names below never replace it.

| Role | Owns | Skills | Routines |
|---|---|---|---|
| Keeper | The day-to-day flow: daily notes, captures, the board's truth | vault-session, vault-daily, vault-capture | daily-note-open, daily-note-close, inbox-triage |
| Librarian | Structure: filing, MOCs, imports promotion, graph hygiene | vault-organize, vault-lint | lint-patrol, weekly-organize, inbox-triage |
| Reviewer | The review ladder and decision revisits | vault-review | weekly-review, monthly-review, quarterly-review, annual-review, decision-revisit-scan |
| Curator | Memory: durable facts, staleness, corrections | vault-memory | memory-refresh |

## Handoffs between roles

Roles hand work to each other through the vault, not through messages:
the Keeper leaves open loops in the daily note, the Librarian files what
the weekly sweep promotes, the Reviewer reads both, and the Curator
records what turned out to be durable. `NEXT SESSION PROMPT.md` is the
shared scratchpad; `System/Log.md` is the shared record.

## When a role has nothing to do

Most routines end with nothing to report on a quiet week. That is the
expected outcome, not a failure. Log the run in one line and stop. Never
invent work to fill a routine: no filler notes, no reorganizing for its
own sake, no summaries of summaries.
