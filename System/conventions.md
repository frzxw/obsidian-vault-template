# Vault conventions

This is the single source of truth for how this vault is organized and how agents
operate inside it. `AGENTS.md` at the vault root points here. If the two ever disagree,
this file wins. ("Edit the rules → the agent's behaviour changes next session.")

## 1. Purpose

This vault stores durable narrative knowledge in Obsidian-flavored Markdown for one
owner, readable and writable by both the human and their AI agents. Code lives in git
repos, runtime state lives in live systems, credentials live in a secrets manager,
never here.

## 2. Organization: ACE frame, PARA placement test

Three top-level spaces answer three questions: what do I know, what time is it,
what am I doing.

- `Atlas/`, knowledge (space): `Notes/` (evergreen atomic notes), `Sources/`
  (one note per source read), `Snippets/` (reusable code), `Logs/` (measured records:
  health, finance, training), `Maps/` (the MOCs), `People/`, `Decisions/`
  (business and cross-cutting decisions)
- `Calendar/`, time: `Daily/`, `Weekly/`, `Monthly/`, `Quarterly/`, `Yearly/`
  (review notes, `YYYY-MM-DD.md` naming), `Handoffs/` (archived session handoffs)
- `Efforts/`, action: `Goals/`, `Projects/` (one folder per project with a defined
  outcome and deadline), `Areas/` (ongoing responsibilities with no end date),
  `Habits/` (one note per habit definition)
- `Inbox/`, unsorted captures; nothing lives here permanently
- `Imports/`, machine-synced raw material (Readwise, Zotero, Web Clipper). Owned by
  the sync tool, never hand-edited, never treated as curated knowledge
- `Views/`, Obsidian Bases files (`.base`): the dashboards and boards. Views read
  frontmatter; they never store content of their own
- `System/`, the vault machinery: this rulebook, `Schema.md`, `Tags.md` (the closed
  tag registry), `Agents.md` (the agent registry), `Queries.md` (the query library),
  `Log.md` (append-only operations
  log), `Memory/` (durable facts about the owner), `Templates/`
- `Archive/`, completed or dormant material. Archive means "do not treat as current
  truth," not "deleted"
- `Attachments/`, images and binaries; excluded from indexes and lint

Inside Efforts, placement follows the PARA test: a note belongs to the most
actionable home it qualifies for (a project before an area, an area before the Atlas).

Navigation layer: `Home.md` at the root (a Bases-embed dashboard), the MOCs in
`Atlas/Maps/`, and `Views/Active Work.base` (the kanban board).

## 3. Source ownership

- The vault owns: plans, decisions, investigations, runbooks, dated findings.
- Git repos own code and config. Live systems own runtime state.
- The secrets manager owns credentials. **NEVER write secrets here**: no API keys, tokens,
  passwords, or private keys in any note.

## 4. Session-start protocol

At the start of every Obsidian-related session, read in this order:
1. `System/Memory/INDEX.md`, then only the Memory files the session actually needs,
   never the whole folder by default.
2. `NEXT SESSION PROMPT.md`, where the last session left off.
3. The most recent file in `Calendar/Daily/`, what just happened.
4. Any note in `Efforts/Projects/**` with `status: active` (project) or `status` in
   (Doing, Next) (feature) modified in the last 7 days, what's currently warm.

That's it. Do not read the whole vault. Do not read archived projects unless asked.
If the relevant context isn't in those files, ask the user rather than guessing.

## 5. During-session behavior

- **Capture by default.** "remember / note / capture this" → a new note in
  `Inbox/YYYY-MM-DD HHmm <slug>.md`. Never auto-file captures elsewhere.
- **Propose, don't silently file.** A new Decision, Person, Area, or archival is suggested
  first; the agent waits for a yes.
- **Anti-nag rule.** Surface inline only high-signal items; everything else rolls into the
  session-end sweep.
- **Memory updates prefer Edit over Write.** Surgical changes, not full rewrites, preserve
  the user's handwritten content.
- **Daily log auto-on.** At session start add a timestamped entry with 2-4 bullets to today's
  daily note Log section; add an outcome line at the end. Skip purely informational sessions.
- **Provenance on every agent write.** A note an agent creates carries
  `generated` (its registry ID plus timestamp) and `model` (the model it is
  running) in frontmatter. A note an agent edits gets `last-edited-by` set to
  its ID. The owner writes as `human`. Together with `System/Log.md`, this is
  the vault's observability layer: any note can answer who wrote it, with
  which model, and who touched it last, without opening the ops log.
- **Session-end promotion sweep.** "This session produced X, Y, Z. Want me to promote any of them?
  X looks like a Resource, Y like a Decision?"
- **Denormalize, then promote.** Capture fast inside the project; lift cross-cutting items
  to shared folders later.
- **End with a handoff.** Archive the outgoing handoff to
  `Calendar/Handoffs/YYYY-MM-DD HHmm <agent>.md`, then rewrite `NEXT SESSION PROMPT.md`:
  done / blocked / next.
- **Log the operation.** Append one line per create / edit / merge / supersede /
  conflict-resolved to `System/Log.md` with the agent ID from `System/Agents.md`.

## 6. Note schemas

- Every note the user cares about must have frontmatter matching one of the types in
  [[Schema]]. `type` is the primary discriminator, exactly one per note.
- Status is a frontmatter property, never a `#status/` tag.
- Dates are ISO `YYYY-MM-DD`. Tags are lowercase and come only from `System/Tags.md`.
- Templates in `System/Templates/` are authoritative: read the relevant template
  before creating a note and follow its frontmatter keys and `##` headings exactly.
- New properties don't exist until they're documented in [[Schema]]. Never change the
  meaning of an existing property, add a new one and migrate.
- One property name carries exactly one type across the whole vault. A name reused
  with a different type corrupts every Bases view that reads it.
- **English only.** All note content (titles, bodies, headings, memory files) is
  written in English, so every agent and every future reader works in one language.
  Quoted source material keeps its original language inside a quote block.
- **Judgment metadata.** Five properties tell an agent how to treat a note,
  and each has exactly one trigger that writes it, because a field without a
  trigger goes stale and stale metadata misleads agents:
  `summary` is written at creation and rewritten when the note changes
  materially. `sensitivity` is set at creation (absent means `private`) and
  only the owner may lower it; agents never quote a `private` note outside
  the vault and never quote a `secret` note at all. `source-type` is set at
  creation and never edited. `confidence` is set at creation on knowledge,
  literature, decision, and memory notes, and changes only when the evidence
  changes. `verified-at` is set whenever `verified` is set or changed.
  `superseded-by` is written by the agent or owner who writes the
  replacement, in the same change, with `supersedes` on the new note. `id`
  is assigned at creation and never changes. `valid-until` is set on memory
  facts that have a known horizon.
- **Template first.** Every typed note starts from its template in
  `System/Templates/`. The template's frontmatter keys and `##` headings are a
  contract: never delete, rename, or reorder them. Add sections below, not instead.
- **One template system: Templater.** The core Templates plugin is disabled in
  the shipped `.obsidian` config, and Templater triggers on file creation, so a
  note created from `System/Templates/` renders its `<% ... %>` syntax instead
  of showing it raw. Daily notes keep their core plugin, which points at the
  same Templater template.

## 7. Board model: document-as-ticket

- A Feature note is a kanban card. `status`: Unplanned → Next → Doing → Waiting → Done.
- Cards appear on `Views/Active Work.base` automatically; dragging a card writes
  `status:` back, no agent action needed. A `Waiting` card records who or what it
  waits on in `waiting-on`.
- Default `status: Unplanned` unless the user signals readiness.
- Subtasks are `- [ ]` / `- [x]` only, never tags. Anything that needs its own due
  date, priority, or context becomes a `task` note instead of a checkbox, Bases
  cannot read checkboxes. Ideas never appear on the board.

## 8. Naming conventions

- Note titles in Title Case.
- Ideas: `YYYY-MM-DD HHmm <slug>.md` (timestamp keeps chronological sort).
- Decisions: `YYYY-MM-DD <slug>.md`.
- Daily and review notes: `YYYY-MM-DD.md` in their `Calendar/` subfolder.
- Project layout: `Efforts/Projects/<Project>/<Project>.md` hub, feature and task
  notes as tickets, `ADR - <name>.md`, `Bug - <name>.md`, plus `assets/` and
  `outputs/` at the project root. Technical ADRs stay colocated with their project;
  business and cross-cutting decisions go to `Atlas/Decisions/`.
- Quote every Templater `<% … %>` value inside YAML frontmatter.

## 9. Wikilinks vs tags

Use `[[wikilinks]]` for entities (projects, features, people, areas, goals). Use
`#tags` for cross-cutting concerns, only from the closed registry in `System/Tags.md`.
Rule of thumb: if it's a thing, wikilink. If it's a quality of a thing, tag. Don't add
tags or wikilinks that aren't justified, sparse beats noisy.

Links go in the note **body**, never only in frontmatter, YAML backlinks are invisible
to the graph. Rename and move notes inside Obsidian so links update automatically.

**Graph standard.** The graph view is a primary navigation surface, so it is kept
clean by rule: every content note links to at least one entity (its project, area,
goal, or a related note) and is linked back to or registered in the nearest MOC.
An isolated note is a defect, not a style choice. Graph color groups are defined
once in `.obsidian/graph.json`, keyed by `type`, do not restyle the graph locally.

Integration is checked, not hoped for. Every content note must be reachable
from the hub layer (`Home.md`, a MOC in `Atlas/Maps/`, or
`NEXT SESSION PROMPT.md`) by following wikilinks; a note can be linked and
still be stranded outside the map. Each type also carries the relations
listed in [[Schema]] (a feature links its project and a related ticket or
person, a literature note links the knowledge note it feeds, and so on).
The linter warns on unreachable notes; the weekly review clears them by
linking the note into its hub or its relations.

**Graph at scale.** Color groups follow the vault areas, so a crowded graph
still reads at a glance: Efforts types (project, goal, feature, task, habit,
area, bug, retro, meeting) are warm clay, ochre, and rust tones; Atlas types
(knowledge, literature, snippet, log, person, decision, adr) are cool slate,
teal, and ink blue; Calendar types (daily, review) are quiet warm grays;
System and hub types (moc, dashboard, memory) are deep ink; the Inbox type
(idea) is dimmed. MOCs and project overview notes are the intended
high-degree hubs, and spokes link to them rather than to each other, which
keeps the layout hub-and-spoke as the note count grows. The global graph is
for orientation only: tags, attachments, and unresolved links stay hidden,
labels fade in on zoom, and detail work happens in the local graph of the
note in hand.

## 10. MOC maintenance

MOCs live in `Atlas/Maps/` and stay thin: a short curated section on top, an embedded
Bases view below, never a hand-maintained exhaustive list that duplicates what a
filtered view already shows. When creating a note that changes navigation, update the
nearest MOC's curated section.

Retrieval runs through `System/Queries.md`, the query library. Agents answer
questions about the vault from its Dataview queries (with core search embeds as
the no-plugin fallback), not by crawling folders. Bases views in `Views/` are
for display; queries are for retrieval; MOCs are for orientation. A question
asked twice earns a named query in the library.

## 11. Hard nos

- Don't read the whole vault on every session.
- Don't reorganize folders without asking.
- Don't archive without asking.
- Don't bulk-edit notes without showing a diff/summary first.
- Don't add plugins or change `.obsidian/` settings.
- Don't `Write` over an existing note when `Edit` would do.
- Don't add `#status/*` tags, status is a frontmatter property, never a tag.
- On a sync/merge conflict: STOP and notify the human. Never auto-merge.
- Never delete user content without explicit confirmation.

## 12. Agent write contract

Rules that keep multiple agents from corrupting each other's work:

- **Search before create.** Before writing a new note, search existing titles,
  aliases, and key terms. If the note already exists, edit it or link to it,
  never create a near-duplicate under a slightly different name.
- **Supersede, never delete.** A fact or decision that stops being true gets
  `status: superseded` and a link to its replacement. History is part of the
  record; deletion is reserved for the owner's explicit instruction.
- **One canonical home.** Every note lives in exactly one folder per §2.
  Cross-references are wikilinks, never copies.
- **Closed vocabulary.** `type`, `status`, and tag values come only from
  [[Schema]], `System/Tags.md`, and this file. An agent that needs a new value
  proposes it to the owner first; it does not invent one mid-write.
- **Grounding.** Answers about the vault cite the notes they came from. If the
  grounding is not in the vault, say so instead of filling the gap from memory.
- **Attribution.** Agent-created or agent-edited notes carry `generated` (agent ID
  from `System/Agents.md` plus timestamp). A fact the owner has confirmed moves to
  `verified`; unconfirmed agent output keeps `review: pending` until accepted.
- **Freshness check.** Re-read the target file immediately before editing it. When
  the vault is git-backed, check `git status` before a batch of edits and commit
  the batch when done.
- **Imports are read-only.** Material in `Imports/` is never edited or moved.
  Promotion copies content into the Atlas with a `sources` link back to the import.

## 13. Inbox processing and reviews

- **Inbox to zero, weekly at the latest.** For each capture ask, in order: Is it
  actionable? Can it be done in two minutes? Does it belong to a project, wait on
  someone, belong on the someday list (`status: someday` on the idea), or is it
  reference? Anything left after two days is processed or deleted at the weekly
  review, fleeting notes do not age in place.
- **Review ladder.** Weekly review follows the template in `System/Templates/`
  (clear inboxes, every active project holds a next action, chase Waiting items,
  scan the coming calendar, revisit someday). Monthly, quarterly, and annual
  reviews use the same `review` type with their own period, rolling goals and
  areas up one level each time.
- **Decision revisit.** A decision whose `revisit-date` has passed surfaces in
  `Views/Decisions.base` and is checked at the monthly review.
- **Vault lint.** The linter in `tools/` validates frontmatter against [[Schema]],
  closed vocabularies, orphan notes, and secret patterns. Run it after any
  Schema or conventions change and at the monthly review; log the result in
  `System/Log.md`.

## 14. Git, backup, and attachments

- **Three separate layers.** Sync moves the vault between devices, git records its
  history, and a backup copy lives outside the vault (an export or snapshot on a
  schedule). Sync is not backup; git is not backup either until it is pushed.
- **Commit discipline.** Atomic commits, Conventional Commits messages, commit at
  session end, never force-push. Agent bulk changes land as reviewable diffs,
  one logical change per commit.
- **Rollback.** A bad agent edit is reverted with `git revert`, never by rewriting
  history. Keep the Obsidian File Recovery core plugin enabled.
- **Attachments.** Files up to 10 MB may live in `Attachments/`, named
  `YYYY-MM-DD <slug>.<ext>`. Larger binaries live in object storage and are linked,
  not embedded. Never attach a screenshot that contains credentials.
- **People notes hold minimal PII.** Record only what the relationship needs:
  a name, a role, and the contact channel the owner actually uses. No identity
  numbers, no private addresses, no third-party personal data.

## 15. Standards and enforcement

Every standard in this file maps to a mechanical check. A rule without a check is
a wish; the linter is what makes these rules real.

| Standard | Rule | Enforced by |
|---|---|---|
| Language | All content in English (§6) | Linter language check (error) |
| Schema | `type` and properties from [[Schema]] only (§6) | Linter schema + enum checks (error) |
| Templates | Notes start from their template; headings are a contract (§6) | Linter heading check (error) |
| Tags | Closed vocabulary from `System/Tags.md` (§6, §9) | Linter tag check (error) |
| Graph | Every content note linked at least once; no orphans (§9) | Linter graph check (error) |
| Graph reachability | Every content note reachable from Home, a MOC, or the handoff prompt (§9) | Linter reachability check (warning) |
| Provenance | Agent-written notes carry `generated` and `model`; edits set `last-edited-by` (§5) | Linter provenance check (warning) |
| Judgment metadata | `sensitivity`, `confidence`, `source-type` stay inside their enums; `id` is unique; `verified` pairs with `verified-at` (§6) | Linter enum and uniqueness checks (error), pair check (warning) |
| Secrets | No credentials in any note (§3) | Linter secret scan + gitleaks (error) |
| Views | Dashboards are Bases files in `Views/` (§2) | Linter Bases structure check (error) |
| Schema source | `System/schema.yaml` is canonical for machines, `System/Schema.md` for humans; the two agree on type and property names (§6) | Linter drift check (error) |
| Consumer fields | Views and Dataview queries reference schema properties or known built-ins only (§6) | Linter consumer field check (error) |
| Coverage | Every type has a template, a filled example, and a read surface, or a waiver in `System/schema.yaml` (§6) | Linter coverage check (error) |
| Skills and routines | Every skill is served by a routine or waived as on-demand; every routine names an existing skill | Linter skill coverage check (error) |
| Generated files | `.obsidian/types.json` and `System/index.json` are generated from `System/schema.yaml`, never hand-edited | `tools/generate.py --check` in CI (error) |

Enforcement runs at three points: the pre-commit hook before a commit lands,
GitHub Actions on every push and pull request, and a manual
`python3 tools/lint_vault.py` run after any Schema, Tags, or conventions change
and at the monthly review. A red linter is fixed before new content is added;
warnings are reviewed at the weekly review.
