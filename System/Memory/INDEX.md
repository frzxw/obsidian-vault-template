---
type: memory
id: 20260101-memory-index
summary: "Index of the Memory files and what each one holds."
sensitivity: internal
source-type: human-stated
confidence: high
category: thread
created: 2026-01-01
updated: 2026-01-01
valid-as-of: 2026-01-01
---

# Memory index

Read this file at session start (conventions §4), then open only the Memory files
the session actually needs. Never read the whole folder by default.

| File | Holds |
|---|---|
| [[about-the-owner]] | Durable facts about the owner: name, role, life and work context. |
| [[preferences]] | How the owner likes to work and be communicated with. |
| [[threads]] | Ongoing threads and open loops that span sessions. |

## Rules

- Memory holds only facts proven durable. Momentary state belongs in the daily note.
- Every Memory fact carries `valid-as-of`; re-confirm stale facts before relying on them.
- A fact that stops being true is edited in place and the change is logged in [[Log]].
