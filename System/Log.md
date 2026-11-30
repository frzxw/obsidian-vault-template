---
type: knowledge
tags: [meta]
---

# Operations log

Append-only. One line per create, edit, merge, supersede, or conflict resolution,
written by the agent that did the work (conventions §5, §12). Never rewrite or
delete lines; a correction is a new line that refers to the old one.

Format: `YYYY-MM-DD HH:MM · <agent-id> · <action> · <note path> · <one-line summary>`

## Log

- 2026-01-01 09:00 · human:owner · create · System/Log.md · Vault initialized from the template.
