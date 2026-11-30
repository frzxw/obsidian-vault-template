# Changelog

All notable changes to this template are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Standardization rules with mechanical enforcement (conventions section 15):
  English-only content, template-first creation with heading contracts, and a
  graph standard that forbids isolated content notes.
- Linter checks for language, template headings, and graph connectivity.
- `.obsidian/graph.json` with color groups per note type.
- Judgment metadata (the agent-awareness tier): `summary`, `sensitivity`,
  `superseded-by` and `supersedes`, `verified-at`, `confidence`,
  `source-type`, `valid-until`, and a stable `id` on every note, each with
  one named write trigger in the conventions so the fields cannot quietly
  go stale. Enums and ID uniqueness are linter errors; the `verified` and
  `verified-at` pair is a warning. All templates generate the `id`, and
  every example note carries the new fields filled in.
- Provenance and observability: agent-written notes record the agent and
  the model in frontmatter (`generated`, `model`, `last-edited-by`), with
  authorship queries in `System/Queries.md` and the ops log as the
  per-operation record.
- Graph integration: a relation contract per note type in the Schema, and
  a linter reachability check (every content note reachable from Home, a
  MOC, or the handoff prompt), on top of the existing degree check.
- One-prompt installation: the README carries a copy-paste prompt and
  `.agents/INSTALL.md` carries the playbook behind it (three setup
  questions, per-host skill install, per-host scheduler install for all
  routines, verification, and a fixed report format).
- `.agents/` toolkit for autonomous upkeep: seven Agent Skills, a four-role
  agent roster, and a scheduler ruleset (ten timed routines plus the
  session-end handoff) with install notes per agent platform.
- Query layer for agents: `System/Queries.md` with named Dataview queries for
  work state, direction, people, reading, and hygiene, plus core search embeds
  as the no-plugin fallback. Dataview is a shipped plugin again, as the
  retrieval engine; dashboards stay on Bases.
- Filled fictional examples in every folder: daily note, weekly, monthly,
  quarterly, and annual reviews, a session handoff, a machine import, an
  archived project, and an example attachment. No folder ships empty.

## [1.0.0] - 2026-12-01

### Added
- ACE folder layout (Atlas, Calendar, Efforts) with no numeric prefixes, plus
  Inbox, Imports, Views, System, Archive, and Attachments.
- Closed frontmatter schema with 22 note types in `System/Schema.md`.
- Native Obsidian Bases views: kanban board, projects, goals, decisions, inbox.
- Multi-agent safety set: agent registry, append-only operations log, tag
  registry, provenance properties, and bridges for Muse (`CLAUDE.md`) and
  Gemini CLI (`GEMINI.md`) alongside `AGENTS.md`.
- Vault linter (`tools/lint_vault.py`), GitHub Actions workflow, gitleaks and
  pre-commit configuration.
- 20 Templater templates covering every note type, including weekly review.
- GitHub community health files: contributing guide, code of conduct, security
  policy, issue and pull request templates, CODEOWNERS.

### Changed
- Dashboards moved from Dataview queries to Bases embeds; Dataview is no longer
  a required plugin.
