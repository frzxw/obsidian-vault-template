---
type: knowledge
tags: [meta]
---

# Agent registry

Every agent that writes to this vault registers here before its first write
(conventions §12). The ID is used in the `generated` property, in
[[Log]], and in handoff file names under `Calendar/Handoffs/`.

| Agent ID | Who | Typical work | First registered |
|---|---|---|---|
| `human:owner` | The vault owner | Everything | 2026-01-01 |
| `agent:example` | Example entry — replace with your agent (e.g. `agent:Muse`) | Notes, planning, reviews | 2026-01-01 |

## Rules

- One ID per agent product, not per session: `agent:Muse`, `agent:gemini`,
  `agent:grok`, `agent:hermes`.
- An unregistered agent does not write. Registering is one row in this table.
- Retired agents keep their row; history in [[Log]] refers to these IDs.
