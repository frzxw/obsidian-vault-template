---
type: knowledge
tags: [meta]
---

# Schema: frontmatter reference

## Shared properties

| Property | Value type | Meaning |
|---|---|---|
| `type` | string | Exactly one type from the table below. |
| `title` | string | Display title. |
| `aliases` | list[string] | Alternate names. |
| `tags` | list[string] | Lowercase, only values registered in `System/Tags.md`. |
| `created` | date `YYYY-MM-DD` | When the note was created. |
| `updated` | date `YYYY-MM-DD` | When the note last changed. |
| `project` | wikilink `[[Project]]` | The top-level project the note belongs to. |
| `generated` | string | Provenance for agent-written notes. |
| `model` | string | The model that wrote the note. |
| `last-edited-by` | string | Whoever changed the note last. |
| `verified` | list[string] | Who confirmed the note's facts. |
| `review` | enum `pending` / `accepted` / `rejected` | Quarantine state. |
| `id` | string | Stable identifier. |
| `summary` | string | One or two sentences. |
| `sensitivity` | enum `public` / `internal` / `private` / `secret` | Sharing gate. |
| `source-type` | enum `human-stated` / `primary-source` / `web` / `agent-inference` / `imported` / `synthesized` | Where the content came from. |
| `confidence` | enum `low` / `medium` / `high` | How far the claims can be trusted. |
| `verified-at` | date `YYYY-MM-DD` | When the facts were last verified. |
| `superseded-by` | wikilink `[[Note]]` | The note that replaces this one. |
| `supersedes` | wikilink `[[Note]]` | The note this one replaces. |
| `valid-until` | date `YYYY-MM-DD` | The fact is not safe to use after this date. |

## Note types

| Type | File location pattern | Properties (name: value type, allowed values) |
|---|---|---|
| `project` | `Efforts/Projects/<P>/<P>.md` | `title`: string · `status`: enum `active`/`dormant`/`archived` · `tags`: list |
| `feature` | `Efforts/Projects/<P>/<Name>.md` | `status`: enum `Unplanned`/`Next`/`Doing`/`Waiting`/`Done` · `project`: wikilink `[[Project]]` · `waiting-on`: string (required when status is `Waiting`) · `created`: date · `tags`: list |
| `meeting` | `Efforts/Projects/<P>/<Name>.md` | `title`: string · `date`: date · `attendees`: list[wikilink] · `project`: wikilink · `tags`: list |
| `person` | `Atlas/People/<Name>.md` | `title`: string · `status`: enum `active`/`dormant`/`archived` · `tags`: list |
| `knowledge` | `Atlas/Notes/<Topic>.md` | `kind`: enum `concept`/`statement`/`question`/`quote` · `sources`: list[wikilink] · `created`: date · `updated`: date · `tags`: list |
| `dashboard` | `Home.md` (root) | `tags`: list |
| `snippet` | `Atlas/Snippets/<name>.md` | `title`: string · `language`: string · `created`: date · `tags`: list |
