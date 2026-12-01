---
name: vault-session
description: Start and end a working session in this vault. Use at the beginning of any session that will read or write vault notes, and again at the end to hand off. Covers the read order, the daily log entry, the promotion sweep, the handoff file, and the closing lint and commit.
---

# Vault session

Routines served: `session-handoff`.

## Start

1. Read, in this order: `System/Memory/INDEX.md`, `NEXT SESSION PROMPT.md`,
   the newest file in `Calendar/Daily/`, then the Memory files the session
   actually needs. Nothing else by default.
2. Check `System/Agents.md`. If your product ID is not registered, add one
   row before writing anything.
3. Open today's daily note. If it does not exist, run the vault-daily
   skill first. Add a Log entry with the time and the session's purpose.
4. Check for warm work with the queries in `System/Queries.md` (active
   projects, features in Doing or Next changed in the last 7 days).

## During

Follow `System/conventions.md`. It is the rulebook; this skill only
sequences the session around it.

## End

1. Promotion sweep: name what the session produced and where each item
   belongs (project note, Atlas, Decision, Memory). File the items the
   owner approved; leave the rest as open loops in the daily note.
2. Close the daily note entry with an outcome line.
3. Archive the outgoing handoff to
   `Calendar/Handoffs/YYYY-MM-DD HHmm <agent-id>.md` (done, blocked,
   next), then rewrite `NEXT SESSION PROMPT.md` to match.
4. Stamp provenance and judgment metadata: notes you created carry
   `generated` (your registry ID plus timestamp), `model`, an `id`, a
   one-line `summary`, `sensitivity` (default `private`), and
   `source-type`. Notes you edited carry `last-edited-by` set to your
   ID. When you verify a note, set `verified-at` to today. When your
   work replaces a note, set `superseded-by` on the old note and
   `supersedes` on the new one in the same change. Triggers are defined
   in conventions section 6; a field with no trigger is left empty.
5. Append one line per create, edit, merge, or supersede to
   `System/Log.md`.
6. Run `python3 tools/lint_vault.py`. Fix what is mechanical; report what
   needs a decision. Do not commit on a red linter.
7. If the vault is a git repo and the tree changed, commit with a
   Conventional Commits message naming the session's outcome.

Done means: the next agent can start from `NEXT SESSION PROMPT.md` alone,
and the log shows what this session changed.
