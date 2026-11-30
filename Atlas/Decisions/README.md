# Decisions — about this folder

This folder holds business and cross-cutting decisions, one file per decision,
named `YYYY-MM-DD <slug>.md` with `type: decision` per [[Schema]].

Every decision file carries at minimum: a short context, the decision taken,
a Decision Owner, and a Revisit Trigger (the condition that reopens it), with a
matching `revisit-date` in frontmatter so [[Views/Decisions.base]] can surface it.
A superseded decision is never deleted: its status becomes `superseded` and its
replacement is linked.

Technical ADRs do not live here; they stay with their project in
`Efforts/Projects/<Project>/`. The index of all decisions is [[MOC - Decisions]].
