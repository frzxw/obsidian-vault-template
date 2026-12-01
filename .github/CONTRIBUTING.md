# Contributing

Thanks for helping improve this template. It is a working system, not a demo:
every file here is read by humans and by AI agents, so clarity beats cleverness.

## Ground rules

- **Schema is append-only.** Never change the meaning of an existing property or
  enum value in `System/Schema.md`. Add a new property and document the migration.
- **Rules live in one place.** Behavior changes go in `System/conventions.md`.
  `AGENTS.md`, `CLAUDE.md`, and `GEMINI.md` stay thin pointers.
- **Tags are closed.** New tags are registered in `System/Tags.md` in the same PR
  that first uses them.
- **No personal data.** Examples stay fictional. Never commit real names, emails,
  or credentials, including in screenshots.
- **English only** for all content, so the template stays usable by everyone.

## Workflow

1. Fork the repository and create a branch: `feat/<short-name>` or `fix/<short-name>`.
2. Make one logical change per pull request.
3. Run the checks locally:
   - `python3 tools/lint_vault.py`
   - `gitleaks detect --config .gitleaks.toml` if you have gitleaks installed.
4. Open the pull request with the template and explain the problem your change
   solves, not only what it changes.

## Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/):
`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`. One atomic change per commit.

## What gets accepted fastest

- A linter check that catches a real failure mode, with a failing example.
- A template or view fix verified against a current Obsidian version.
- Documentation that removes a step a new user currently has to guess.

## Releasing

The maintainer cuts a release from the changelog. Move the entries under
`## [Unreleased]` in `CHANGELOG.md` into a new version heading
(`## [X.Y.Z] - YYYY-MM-DD`), leave an empty Unreleased section above it,
tag the commit `vX.Y.Z`, and create the GitHub release from that tag with
the version's changelog section as the release notes.
