---
type: knowledge
id: 20260101-queries
summary: "The query library: named Dataview and core search queries for reading the vault fast."
sensitivity: internal
source-type: human-stated
tags: [meta]
---

# Queries: reading the vault fast

Agents read this vault through queries, not by opening folders. This file is
the query library: every query below answers one question the owner or an
agent asks often, written against [[Schema]] and the folder layout in
[[conventions]]. Copy a query, run it, work from the result.

Two engines are supported:

- **Dataview** (community plugin) runs the `dataview` blocks. It is the fast
  path for agents: one query replaces a folder crawl, and DataviewJS is
  available when a question needs computation DQL cannot express.
- **Core search embeds** (the `query` blocks at the bottom) run on stock
  Obsidian with no plugin. They are the fallback, and they double as live
  panels inside notes.

Dashboards for the owner stay in `Views/` as Bases files. Queries are for
retrieval; Bases are for display. Neither replaces the other.

One scoping rule applies throughout: queries that list knowledge notes
exclude the `System` folder, whose registry files carry `type: knowledge`
for the linter only and are not knowledge notes.

## Work state

Active projects, with deadline and goal:

```dataview
TABLE status, deadline, goal, last-reviewed
FROM "Efforts/Projects"
WHERE type = "project" AND status = "active"
SORT deadline ASC
```

Features waiting on someone else, oldest due first:

```dataview
TABLE project, waiting-on, due, priority
FROM "Efforts/Projects"
WHERE type = "feature" AND status = "Waiting"
SORT due ASC
```

Tasks due in the next 7 days:

```dataview
TABLE project, due, priority, context
WHERE type = "task" AND status != "done" AND status != "cancelled"
  AND due AND due <= date(today) + dur(7 days)
SORT due ASC
```

Open bugs by severity:

```dataview
TABLE project, severity, date
WHERE type = "bug" AND status = "open"
SORT severity ASC, date ASC
```

## Direction

Goals and how they are measured:

```dataview
TABLE status, target-date, measure, area
FROM "Efforts/Goals"
WHERE type = "goal"
SORT status ASC, target-date ASC
```

Decisions whose revisit date has arrived (check at the monthly review):

```dataview
TABLE date, owner, revisit-date
FROM "Atlas/Decisions"
WHERE type = "decision" AND revisit-date AND revisit-date <= date(today)
SORT revisit-date ASC
```

Areas not reviewed in the last 30 days:

```dataview
TABLE last-reviewed, review-cadence
FROM "Efforts/Areas"
WHERE type = "area" AND status = "active"
  AND (!last-reviewed OR last-reviewed < date(today) - dur(30 days))
SORT last-reviewed ASC
```

## People and reading

Follow-ups that are due:

```dataview
TABLE role, organization, last-contact, next-follow-up
FROM "Atlas/People"
WHERE type = "person" AND status = "active"
  AND next-follow-up AND next-follow-up <= date(today)
SORT next-follow-up ASC
```

The reading queue:

```dataview
TABLE status, medium, progress, rating
FROM "Atlas/Sources"
WHERE type = "literature" AND (status = "to-read" OR status = "reading")
SORT status ASC, progress DESC
```

## Habits, snippets, meetings, and retros

Active habits and the cadence each one runs on:

```dataview
TABLE cadence, area, started
FROM "Efforts/Habits"
WHERE type = "habit" AND status = "active"
SORT file.name ASC
```

Snippets, grouped by the project they came from:

```dataview
TABLE rows.file.link AS "Snippets", rows.language AS "Language"
WHERE type = "snippet"
GROUP BY source
SORT source ASC
```

Recent meetings, newest first:

```dataview
TABLE date, project, attendees
WHERE type = "meeting"
SORT date DESC
LIMIT 10
```

Meetings that still hold open follow-ups:

```dataview
LIST
WHERE type = "meeting" AND any(file.tasks, (t) => !t.completed)
SORT date DESC
```

Retros, newest first (what each project last learned about itself):

```dataview
TABLE date, project, summary
WHERE type = "retro"
SORT date DESC
```

## Authorship and activity

Every note an agent wrote, newest first (the observability view; the same
record lives per-operation in `System/Log.md`):

```dataview
TABLE generated, model, last-edited-by, file.mtime AS "Changed"
WHERE generated
SORT file.mtime DESC
LIMIT 30
```

Notes per agent and model:

```dataview
TABLE length(rows) AS "Notes"
WHERE generated
GROUP BY generated + " / " + model
```

## Judgment metadata

Low-confidence notes, to corroborate before acting on them:

```dataview
TABLE summary, source-type, verified-at
WHERE confidence = "low"
SORT file.mtime ASC
```

Verified notes whose verification is older than 90 days:

```dataview
TABLE verified, verified-at, summary
WHERE verified AND verified-at AND verified-at < date(today) - dur(90 days)
SORT verified-at ASC
```

Superseded notes (history only; follow the link to the replacement):

```dataview
TABLE superseded-by, summary
WHERE superseded-by
SORT file.name ASC
```

Notes with no summary yet (triage debt; clear at the weekly review):

```dataview
LIST
WHERE type AND !summary AND !startswith(file.path, "System/Templates")
SORT file.mtime ASC
```

## Hygiene

Inbox captures, oldest first (anything older than 2 days gets processed at
the weekly review at the latest):

```dataview
TABLE status, created
FROM "Inbox"
WHERE type = "idea"
SORT created ASC
```

Memory facts not re-confirmed in 90 days:

```dataview
TABLE category, valid-as-of, updated
FROM "System/Memory"
WHERE type = "memory" AND valid-as-of AND valid-as-of < date(today) - dur(90 days)
SORT valid-as-of ASC
```

Orphan notes (the linter reports these too; Dataview shows them live):

```dataview
LIST
FROM "" AND -"System" AND -"Calendar" AND -"Imports" AND -"Attachments"
WHERE length(file.inlinks) = 0 AND length(file.outlinks) = 0
SORT file.mtime ASC
```

Recently changed notes, for picking up where the last session stopped:

```dataview
TABLE type, status, file.mtime AS "Changed"
FROM "" AND -"System/Templates" AND -"Imports"
SORT file.mtime DESC
LIMIT 20
```

## Core search embeds (no plugin needed)

Active projects:

```query
path:"Efforts/Projects" [type:project] [status:active]
```

Open follow-ups across people notes:

```query
path:"Atlas/People" [next-follow-up:<=today]
```

Everything tagged for follow-up:

```query
tag:#follow-up
```

## Rules for new queries

- A query that answers a recurring question belongs in this file, named by
  the question it answers, not by its syntax.
- Queries read frontmatter. A query that needs a field the schema does not
  have is a schema proposal first (conventions section 6), never a workaround
  that parses note bodies.
- Keep the Dataview and core versions of a question next to each other when
  both exist, so the fallback never drifts from the fast path.
