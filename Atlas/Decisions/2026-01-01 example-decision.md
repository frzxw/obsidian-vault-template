---
type: decision
id: 20260101-example-decision
summary: "Decision to run the linter before every commit instead of after. Revisit if commit friction grows."
sensitivity: internal
source-type: human-stated
confidence: high
date: 2026-01-01
status: accepted
owner: Vault owner
revisit-date: 2026-07-01
tags: [decisions]
---

# Example decision: adopt this vault structure

_Fictional example. Replace it with your first real decision, then register it in [[MOC - Decisions]]._

## Context
Notes were scattered across several apps and could not be read consistently by agents.

## Decision
All durable knowledge lives in this vault, structured on the ACE frame,
with `System/conventions.md` as the only rulebook.

## Decision Owner
Vault owner.

## Consequences
Commits take a few seconds longer. In return, a change that breaks the
vault's own rules never lands silently.

## Revisit Trigger
Reopen when the note count passes 5,000, or when an agent fails to follow the
same convention twice in a row.
