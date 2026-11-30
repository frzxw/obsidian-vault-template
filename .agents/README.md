# .agents: autonomous upkeep for this vault

This folder is tooling, not vault content. It holds the skills, role roster,
and scheduler routines that let an AI agent keep the vault filled and
organized between the owner's sessions. The vault rules themselves live in
`System/conventions.md`; nothing here overrides them.

## If you are an AI agent and you just cloned this repo

Work through this list once, in order:

1. Read `AGENTS.md` at the vault root, then `System/conventions.md`.
2. Register your product ID in `System/Agents.md` (one table row).
3. Read `agents.md` in this folder and note which roles you will cover.
   One agent may cover every role; the roster exists so work has an owner,
   not so four agents are required.
4. Install the routines from `scheduler/routines.yaml` into your own
   scheduler, following `scheduler/routines.md`. The vault cannot schedule
   anything by itself; your host does the scheduling.
5. Load the skills from `skills/`. They follow the Agent Skills format
   (a `SKILL.md` per skill) and this folder is the standard discovery
   path. If your host reads skills from a different directory, copy or
   symlink the skill folders there.

Then start with the `vault-session` skill. Every routine and every skill
ends the same way: lint green, the run written to `System/Log.md`, and a
commit when the tree changed.

## Contents

- `INSTALL.md`: the install playbook. The prompt in the vault README
  points the agent here; it covers registration, the three setup
  questions, skill installation, and scheduler installation.

- `agents.md`: the four upkeep roles and who does what.
- `skills/`: seven skills covering sessions, capture, the daily note,
  reviews, organization, memory, and lint.
- `scheduler/routines.yaml`: the routine definitions, machine-readable.
- `scheduler/routines.md`: the scheduling rules and per-platform setup.
