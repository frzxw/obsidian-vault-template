---
title: Bug - Example Bug
date: 2026-01-04
project: "[[Example Project]]"
type: bug
id: 20260106-example-bug
summary: "Review cards repeat inside one session instead of spacing across days."
sensitivity: private
source-type: human-stated
status: open
severity: medium
tags: [bug]
---

# Bug: Example Bug

_Example bug note. One file per bug, linked from its project note._

## Symptom
What breaks, where, and how it was noticed.

## Environment
Example Project review queue, local development build, seeded demo data.

## Steps to reproduce
1. Step one
2. Step two

## Investigation
Ruled out a caching fault first: the queue itself holds the repeated
cards. Traced the session write and found it lands after the queue
renders, so a second render in the same session reads stale state.

## Root cause
(Fill in after diagnosis. Name two candidate causes before settling on one.)

## Fix
-

## Prevention
Write session state before rendering the queue, and cover the order
with a test.

## Related
- Project: [[Example Project]]
- Feature: [[Example Feature]]
