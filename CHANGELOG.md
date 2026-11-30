# Changelog

All notable changes to this template are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
