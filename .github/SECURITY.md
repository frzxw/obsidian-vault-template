# Security Policy

## The vault rule

This template is designed so a vault built from it never stores credentials:
no API keys, tokens, passwords, or private keys in any note
(`System/conventions.md` section 3). The linter and the gitleaks configuration
in this repository enforce that rule mechanically.

## Reporting a vulnerability

If you find a way this template could leak secrets or private data, for example
a linter gap, an unsafe default in the shipped `.obsidian/` configuration, or a
workflow flaw, please report it privately through GitHub's
**Report a vulnerability** button under the Security tab of this repository
instead of opening a public issue.

Please include the affected file, the Obsidian or tool version, and a minimal
reproduction. Reports are acknowledged within 7 days.

## Supported versions

Only the latest release on the `main` branch is supported. Vaults are personal
copies: once you generate a vault from this template, its security is yours to
maintain, starting with keeping your own notes free of credentials.
