---
type: dashboard
id: 20260101-home
summary: "Vault dashboard: board, inbox, goals, and decisions at a glance. Start here."
sensitivity: internal
source-type: human-stated
tags: [dashboard]
---

# Home

> [!info] How this dashboard works
> Every panel below is an embedded [Obsidian Bases](https://help.obsidian.md/bases) view from `Views/`.
> Panels read note frontmatter live, keep the schema discipline in [[Schema]] and the panels stay correct.
> Edit a panel by opening its `.base` file, not this note.

## Board: Active Work

![[Views/Active Work.base]]

## Projects

![[Views/Projects.base]]

## Goals

![[Views/Goals.base]]

## Decisions

![[Views/Decisions.base]]

## Inbox: process to zero

![[Views/Inbox.base]]

## Navigate

- [[MOC - Projects]] · [[MOC - Decisions]] · [[MOC - Sessions]] · [[MOC - Topics]]
- Reviews live in `Calendar/`, start one from the `review` or `weekly-review` template in `System/Templates/`.
- Rules: [[conventions]] · Schema: [[Schema]] · Tags: [[Tags]] · Agents: [[Agents]] · Queries: [[Queries]] · Ops log: [[Log]]

> [!warning] Vault hygiene
> Orphan notes, schema violations, and secret patterns are checked by the linter, not by a dashboard query:
> run `python3 tools/lint_vault.py` after schema changes and at the monthly review, then log the result in [[Log]].
