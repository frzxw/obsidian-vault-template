---
name: vault-organize
description: Keep the vault structure clean: file promotions, update MOCs, promote Imports, and fix graph hygiene. Use on the lint-patrol routine's structural findings and whenever notes were created or moved. Covers the placement test and orphan linking.
---

# Vault organize

Routines served: `weekly-organize`.

## Placement

A note lives in exactly one home, chosen by the PARA test in conventions
section 2: the most actionable place it qualifies for. Projects before
areas, areas before the Atlas, the Atlas before the Archive. When a note
moves, move it inside Obsidian when a human is present (links update
automatically); an agent moving files on disk must update every inbound
wikilink in the same change.

## Filing work

1. Promotions out of the Inbox follow the vault-capture skill.
2. Imports promotion: copy the useful part of an `Imports/` file into a
   new Atlas note from the matching template, put the import in the new
   note's `sources`, and leave the import file untouched.
3. After any create or move, update the nearest MOC's curated section in
   `Atlas/Maps/`. Bases views update themselves; MOCs do not.
4. Renames keep the old name in `aliases` so old links and searches
   still land.

## Graph hygiene

1. Run the orphan query from `System/Queries.md` (or read the linter
   output). For each isolated content note, either link it to its
   project, area, goal, or a related note, or register it in the
   nearest MOC. Both is better.
2. A note that cannot be linked honestly is a finding for the owner,
   not a note to force into the graph with a meaningless link.

## Limits

- No folder reorganization and no archiving without the owner's yes
  (conventions section 11). Propose with the reason and the list of
  affected notes; wait.
- Bulk edits are shown as a summary before they run.
- Every move and promotion is logged in `System/Log.md`.
