---
name: vault-daily
description: Create and close the daily note. Use on the daily-note-open and daily-note-close routines, and whenever a session starts and today's note is missing. Covers the Focus lines, the Log, and carrying open loops forward.
---

# Vault daily

Routines served: `daily-note-open`, `daily-note-close`.

## Open (morning)

1. If `Calendar/Daily/YYYY-MM-DD.md` for today exists, stop; the note is
   already open.
2. Create it from `System/Templates/daily-note.md`. In Obsidian this is
   the daily-notes core plugin; from an agent, copy the template and
   replace the Templater dates with today's date.
3. Draft the Focus section from three sources, in this order:
   `NEXT SESSION PROMPT.md` (the Next list), the board (features in Next
   or Doing, from `System/Queries.md`), and yesterday's Tomorrow line.
   Three lines at most. The owner edits them; the draft only saves the
   blank page.

## Close (evening)

1. Move finished Focus items to Done and check them. Checked means
   finished and verified, not started.
2. Write the Log entries the day is missing: sessions, decisions,
   findings, each with links to the notes they touched.
3. Decisions taken in the Log get promoted to their own decision or ADR
   files at the session-end sweep; the Log line keeps a link.
4. Carry every unfinished item into Open loops with its owner, then
   write the Tomorrow line: the first move of the next day.
5. Log the close in `System/Log.md` and commit if the tree changed.

## Rules

- One daily note per day. Corrections edit the day's note in place.
- The daily note is a logbook, not a knowledge store. Anything durable
  leaves for its canonical home at the sweep; the daily note keeps the
  link.
