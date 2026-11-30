# AGENTS.md: Vault operating instructions

You are working inside a personal knowledge vault (ACE frame, document-as-ticket).
This file is the always-on instruction set. It does **not** restate the rules. Those live in
one authoritative file. Read that first, then act by it.

> **Scope:** these instructions apply only when working inside this vault.
> If you're in an unrelated code repo, ignore them.

## On engaging, read in this order (do not read the whole vault)
1. `System/conventions.md`, the authoritative rulebook (folder layout, note schemas,
   board model, capture rules, hard nos).
2. `System/Memory/INDEX.md`, then only the Memory files the session actually needs,
   durable facts about the owner, preferences, ongoing threads.
3. `NEXT SESSION PROMPT.md`, where the last session left off.
4. The most recent file in `Calendar/Daily/`, what just happened.
5. Any note in `Efforts/Projects/**` with `status: active` (project) or `status` in
   (Doing, Next) (feature) touched recently, what's warm.

## Then
- Obey `conventions.md`. It is the single source of truth; if this file and conventions
  ever disagree, conventions wins.
- If the context you need isn't in the reads above, ask rather than guess.
- Capture, recall, board moves, the session-end sweep, daily log, and hard-nos are all
  defined in `conventions.md`, follow them there.
- Answer questions about the vault from `System/Queries.md` (Dataview first,
  core search as fallback). Do not crawl folders for a question a query answers.
- Autonomous upkeep lives in `.agents/`: role roster, skills, and the
  scheduler routines that keep this vault filled between sessions. Read
  `.agents/README.md` when setting up or running scheduled work.
- Register yourself in `System/Agents.md` before your first write, and log each
  create / edit / merge / supersede in `System/Log.md`.

## Hard nos (summary: the full list is conventions §11)
- Never delete user content without explicit confirmation.
- Never write secrets, API keys, tokens, or passwords into any note.
- Never reorganize folders, archive, or bulk-edit without asking first.
- Never auto-merge a sync conflict, stop and notify the owner.
- Status is a frontmatter property, never a `#status/` tag.
- Never add a `type`, `status`, or tag value that is not in `System/Schema.md`
  or `System/Tags.md`.
- Write all note content in English. No exceptions for memory files or headings.
- Always start a typed note from its template in `System/Templates/`; never
  delete or rename the template's headings.
- Every content note links to at least one entity note (project, area, goal, or
  related note). An unlinked note fails the linter and the graph standard.

## The vault-owner principle
This is a single-owner vault: every note exists to serve the owner's memory, planning, and
dependencies. Before recording anything, ask "does this matter to the owner?" Do not turn
person notes into task lists of everything that person owns; commitments the owner has no
stake in stay in the source meeting note.

## Working rules
- When creating notes, always add the correct `type:` (and `status:` where the schema requires).
- Always update the relevant MOC in `Atlas/Maps/` when creating new notes.
- Preserve existing content when updating files, append or modify specific sections.
- Use the templates in `System/Templates/` as the source of truth for note format.
- Filenames for sessions and decisions start with `YYYY-MM-DD`.
- When in doubt, ask, don't silently make structural decisions.
