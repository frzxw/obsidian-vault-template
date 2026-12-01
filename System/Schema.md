---
type: knowledge
tags: [meta, schema]
---

# Schema: frontmatter reference

The single source of truth for every frontmatter property in this vault.
`type` is the primary discriminator used by every dashboard and board.
Canonical for humans: this file. The machine-readable mirror is
`System/schema.yaml`, canonical for machines; the linter errors when the
two disagree on type or property names.

> Discipline: a property does not exist until it is documented here.
> Never change the meaning of an existing property, add a new one and migrate.
> One property name carries exactly one value type across the whole vault;
> a name reused with a different type breaks every Bases view that reads it.

## Shared properties

These mean the same thing on every note type:

| Property | Value type | Meaning |
|---|---|---|
| `type` | string | Exactly one type from the table below. |
| `title` | string | Display title; defaults to the file name when omitted. |
| `aliases` | list[string] | Alternate names. Agents search aliases before creating a note (conventions §12). |
| `tags` | list[string] | Lowercase, only values registered in `System/Tags.md`. |
| `created` | date `YYYY-MM-DD` | When the note was created. |
| `updated` | date `YYYY-MM-DD` | When the note last changed materially. |
| `project` | wikilink `[[Project]]` | The top-level project the note belongs to. Always a wikilink, never a plain string. |
| `generated` | string | Provenance for agent-written notes: `agent-id` from `System/Agents.md` plus ISO timestamp. Set once, at creation. |
| `model` | string | The model that wrote the note, as the model identifies itself (for example `claude-sonnet-4-5`). Set alongside `generated`; the pair is the authorship record. |
| `last-edited-by` | string | `agent-id` or `human`: whoever changed the note last. Updated on every material edit, by agents and noted for the owner. |
| `verified` | list[string] | Who confirmed the note's facts (`human:<name>` or an agent ID). |
| `review` | enum `pending` / `accepted` / `rejected` | Quarantine state for agent output awaiting the owner's check. |
| `id` | string | Stable identifier assigned at creation, format `YYYYMMDD-<slug>`, unique across the vault. Never changes, even when the note is renamed; the old name goes to `aliases` instead. |
| `summary` | string | One or two sentences: what this note is and when to use it. Written at creation and rewritten when the note changes materially, so an agent can triage without opening the body. |
| `sensitivity` | enum `public` / `internal` / `private` / `secret` | Sharing gate. `public` may be quoted anywhere, `internal` stays inside the owner's tools, `private` stays in the vault, `secret` is referenced by title only. Absent means `private`. Only the owner may lower it. |
| `source-type` | enum `human-stated` / `primary-source` / `web` / `agent-inference` / `imported` / `synthesized` | Where the content came from. Set at creation and never edited. On conflict, `human-stated` beats `agent-inference` and `synthesized`. |
| `confidence` | enum `low` / `medium` / `high` | How far the note's claims can be trusted. `low` means corroborate before acting. Coarse on purpose; numeric scores are not used. |
| `verified-at` | date `YYYY-MM-DD` | When the note's facts were last verified. Set whenever `verified` is set or changed. |
| `superseded-by` | wikilink `[[Note]]` | The note that replaces this one. Written by whoever writes the replacement, in the same change. A superseded note is history: do not cite or act on it. |
| `supersedes` | wikilink `[[Note]]` | The note this one replaces; the inverse of `superseded-by`. |
| `valid-until` | date `YYYY-MM-DD` | Memory facts only: the fact is not safe to use after this date. Pairs with `valid-as-of` to form the validity window. |

## Note types

| Type | File location pattern | Properties (name: value type, allowed values) |
|---|---|---|
| `project` | `Efforts/Projects/<P>/<P>.md` | `title`: string · `status`: enum `active`/`dormant`/`archived` · `stack`: list[string] · `repo-url`: string (url) · `goal`: wikilink `[[Goal]]` · `area`: wikilink `[[Area]]` · `started`: date · `deadline`: date · `last-reviewed`: date · `last-dependency-check`: date · `client-work`: bool · `tags`: list, e.g. `[project]` |
| `goal` | `Efforts/Goals/<Goal>.md` | `title`: string · `status`: enum `active`/`achieved`/`dropped`/`someday` · `target-date`: date · `measure`: string (how success is counted) · `area`: wikilink `[[Area]]` · `tags`: list |
| `feature` (ticket) | `Efforts/Projects/<P>/<Name>.md` | `status`: enum `Unplanned`/`Next`/`Doing`/`Waiting`/`Done` · `parent`: wikilink `[[Project]]` · `project`: wikilink `[[Project]]` (always top level) · `due`: date · `priority`: enum `low`/`medium`/`high` · `waiting-on`: string (required when status is `Waiting`) · `created`: date · `tags`: list |
| `task` | `Efforts/Projects/<P>/<Name>.md` or `Calendar/Daily/` | `status`: enum `todo`/`doing`/`done`/`cancelled` · `due`: date · `scheduled`: date · `priority`: enum `low`/`medium`/`high` · `project`: wikilink (optional) · `context`: string (e.g. `@home`, `@computer`) · `tags`: list |
| `habit` | `Efforts/Habits/<Habit>.md` | `title`: string · `status`: enum `active`/`paused`/`retired` · `cadence`: string (e.g. `daily`, `3x/week`) · `area`: wikilink `[[Area]]` · `started`: date · `tags`: list |
| `adr` | `Efforts/Projects/<P>/ADR - <name>.md` or `Atlas/Decisions/` | `title`: string · `date`: date · `status`: enum `proposed`/`accepted`/`rejected`/`superseded` · `project`: wikilink · `tags`: `[adr]` |
| `decision` (business) | `Atlas/Decisions/YYYY-MM-DD <slug>.md` | `date`: date · `status`: enum `pending`/`accepted`/`superseded` · `owner`: string (who decided) · `revisit-date`: date (when to re-check) · `tags`: `[decisions]` (+ body sections: Decision Owner, Revisit Trigger) |
| `bug` | `Efforts/Projects/<P>/Bug - <name>.md` | `title`: string · `date`: date · `project`: wikilink · `status`: enum `open`/`fixed` · `severity`: enum `low`/`medium`/`high`/`critical` · `tags`: `[bug]` |
| `idea` | `Inbox/YYYY-MM-DD HHmm <slug>.md` | `status`: enum `new`/`someday`/`promoted`/`dropped` · `promoted-to`: wikilink (set when promoted) · `created`: date |
| `daily` | `Calendar/Daily/YYYY-MM-DD.md` | `date`: date `YYYY-MM-DD` · `tags`: `[daily]` |
| `review` | `Calendar/Weekly|Monthly|Quarterly|Yearly/YYYY-MM-DD.md` | `date`: date · `period`: enum `weekly`/`monthly`/`quarterly`/`annual` · `tags`: `[review]` |
| `meeting` | `Efforts/Projects/<P>/YYYY-MM-DD <title>.md` | `title`: string · `date`: date · `attendees`: list[wikilink] · `project`: wikilink · `tags`: `[meeting]` |
| `snippet` | `Atlas/Snippets/<name>.md` | `title`: string · `language`: string · `source`: string (origin project name) · `created`: date · `tags`: `[snippet]` |
| `literature` | `Atlas/Sources/<name>.md` | `title`: string · `source`: string · `source-url`: string (url) · `authors`: list[string] · `status`: enum `to-read`/`reading`/`read`/`reference` · `medium`: enum `book`/`article`/`paper`/`video`/`podcast`/`course` · `rating`: number 1–5 · `progress`: number 0–100 (%) · `date-read`: date · `project`: wikilink (optional) · `tags`: `[literature]` |
| `knowledge` | `Atlas/Notes/<Topic>.md` | `kind`: enum `concept`/`statement`/`question`/`quote` · `sources`: list[wikilink] · `created`: date · `updated`: date · `tags`: list (lowercase) |
| `log` | `Atlas/Logs/YYYY-MM-DD <slug>.md` | `date`: date · `category`: enum `health`/`finance`/`training`/`other` · `metric`: string (what was measured) · `value`: number · `unit`: string · `project`: wikilink (optional) · `tags`: list |
| `area` | `Efforts/Areas/<Area>.md` | `status`: enum `active`/`dormant` · `created`: date · `last-reviewed`: date · `review-cadence`: string (e.g. `monthly`) · `tags`: list |
| `person` | `Atlas/People/<Name>.md` | `status`: enum `active`/`dormant`/`archived` · `role`: string · `organization`: string · `contact`: string (the one channel actually used) · `last-contact`: date · `next-follow-up`: date · `follow-up-cadence`: string · `birthday`: date (month and day) · `tags`: `[people]` |
| `memory` | `System/Memory/*.md` | `category`: enum `preferences`/`thread`/`person`/`decision` · `created`: date · `updated`: date · `valid-as-of`: date (when this fact was last confirmed true) |
| `retro` | `Efforts/Projects/<P>/…` | `title`: string · `date`: date · `project`: wikilink · `tags`: `[retro]` |
| `dashboard` | `Home.md` (root) | `tags`: `[dashboard]` |
| `moc` | `Atlas/Maps/MOC - *.md` | `tags`: `[moc]` |

One clarification on the `knowledge` type: the System registry files (this
Schema, Tags, Agents, and Log) also carry type `knowledge`, because they are
reference notes. Queries and views that list knowledge notes must exclude
the `System/` folder, or the registry files show up as ordinary knowledge.

## Writing rules

- One `type` per note; property keys are lowercase kebab-case.
- Dates are always ISO `YYYY-MM-DD`, never free text.
- Time-bound types carry their anchor date in the file name.
- Every Templater `<% … %>` value inside frontmatter must be quoted.
- A property listed as a wikilink is written as `"[[Name]]"` in YAML, quoted.

## Relations: what each type links to

Frontmatter carries the `project` link. The body carries the rest. A note
is integrated when it holds its type's relations:

| Type | Links to |
|---|---|
| `project` | Its `goal`, its `area`, related projects |
| `feature` / `task` / `bug` | Its project (property), plus a related ticket, person, or decision when one exists |
| `goal` | Its `area`, the projects that serve it |
| `area` | The goals and projects under it |
| `habit` | The goal or area it supports |
| `decision` / `adr` | The projects or areas it affects; the decision it supersedes, when any |
| `person` | A project, decision, or meeting they are part of |
| `literature` | The knowledge note it feeds; its source in `sources` |
| `knowledge` | Another knowledge note, a MOC, or the project it informs |
| `snippet` | The project that uses it |
| `log` | The area or habit it measures |
| `daily` / `review` | The notes the period touched, linked from the Log and summary |
| `memory` | Registered in `System/Memory/INDEX.md`; body links to the notes that support the fact |
| `moc` / `dashboard` | Hubs: they link out to everything in their scope |
