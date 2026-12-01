# Changelog

All notable changes to this template are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- The Self-hosted LiveSync plugin (v1.0.53, by vrtmrz, MIT) is bundled in
  `.obsidian/plugins/obsidian-livesync` and enabled in
  `community-plugins.json`, so a fresh vault from this template can sync
  as soon as a backend from the deploy pack is configured.
- `deploy/`, a Self-hosted LiveSync deployment pack with three sync
  routes (Cloudflare R2, Fly.io CouchDB, own VPS with Docker) and the
  compose stack, CouchDB settings, and Caddyfile for the VPS route.

## [1.1.0] - 2026-12-01

### Added
- Gap-closure pass over the whole template (31 audited gaps): the linter
  now parses frontmatter with a real YAML-subset parser, derives its rules
  from the schema, and ships with a fixture test suite.
- `System/schema.yaml`, the machine-readable schema. The linter validates
  against it and fails when `System/Schema.md` drifts from it.
- `tools/generate.py`, which generates `.obsidian/types.json` (the
  Obsidian property type registry) and `System/index.json` (a
  machine-readable note index for agents) from the schema, with a
  `--check` drift gate wired into CI.
- Linter coverage checks: field references inside Bases views and
  Dataview queries must exist in the schema; every note type needs a
  template, a filled example, and a read surface or a recorded waiver;
  every agent skill must be served by a routine; the deprecated singular
  property names (`tag`, `alias`, `cssclass`) are errors; findings can be
  printed with `--format json`.
- The `retro` type is complete: template, filled example, and a named
  query. Habits, snippets, and meetings gained named queries, and the
  Inbox view now shows only unprocessed captures.
- A `weekly-organize` routine (Sundays 18:00) serves the vault-organize
  skill, and every skill names the routines it serves.
- Graph view finished for scale: color groups for all 22 types in muted
  families by vault area, hub-and-spoke force settings, and a graph
  standard for large vaults in the conventions.

### Fixed
- `.obsidian/templates.json`, `.obsidian/bookmarks.json`, and
  `.obsidian/types.json` are tracked in git; clones no longer lose them.
- One template system: the core templates plugin is off and Templater
  renders on file creation, so notes no longer carry raw Templater
  syntax. `core-plugins.json` uses the modern object format.
- Example notes carry every heading their templates require, the log
  example follows the Schema file pattern, and new literature notes no
  longer start life with a read date.
- The corrupted duplicated fragment in `llms.txt` is removed, the README
  claims match the shipped template, and both install paths include the
  pre-commit step. A written release process lives in CONTRIBUTING.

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
