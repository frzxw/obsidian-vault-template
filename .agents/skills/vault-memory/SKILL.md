---
name: vault-memory
description: Curate the vault's Memory: durable facts about the owner. Use on the memory-refresh routine, when a session produces a fact that will still matter in a month, and when a remembered fact turns out wrong. Covers what belongs in Memory, staleness checks, and corrections.
---

# Vault memory

Routines served: `memory-refresh`.

## What belongs here

`System/Memory/` holds facts proven durable: who the owner is, how they
work, threads that span months. The test is one question: will this
still be true and useful in a month? Momentary state, today's mood, and
one-off task detail go in the daily note instead.

## Add or change a fact

1. Read `System/Memory/INDEX.md`, then the one file the fact belongs in
   (about-the-owner, preferences, threads, or a topic file).
2. Search before writing: if the fact is already there, edit that line.
   Memory files hold one line per fact; a correction replaces the old
   line, it does not pile up next to it.
3. Set `updated` and `valid-as-of` to today on the file you touched.
   New facts carry `source-type` and `confidence`; a fact with a known
   horizon also carries `valid-until`. A fact the owner stated is
   `source-type: human-stated`; a fact you inferred is
   `agent-inference` with `confidence` no higher than `medium` until
   the owner confirms it.
4. Log the change in `System/Log.md`.

## Refresh (weekly routine)

1. Run the stale-memory query in `System/Queries.md` (facts with
   `valid-as-of` older than 90 days).
2. For each stale fact, either re-confirm it against a current source
   (a recent daily note, a project note, the owner) and update
   `valid-as-of`, or mark it for the owner in the weekly review. Never
   re-confirm a fact from the Memory file itself; that proves nothing.
3. Threads that finished leave `threads.md`; the outcome is recorded in
   the daily note or the project note, and the thread line is removed.

## Limits

- No secrets, credentials, or ID numbers in Memory, ever.
- Facts about other people stay minimal (conventions section 14) and
  live in their person note, not in Memory, unless the owner directs it.
