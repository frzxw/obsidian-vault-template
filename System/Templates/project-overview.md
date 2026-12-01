---
title: "<% tp.file.title %>"
status: active
type: project
id: "<% tp.date.now('YYYYMMDD') %>-<% tp.file.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') %>"
summary:
sensitivity: private
source-type:
stack: []
repo-url:
started: "<% tp.date.now('YYYY-MM-DD') %>"
goal:
area:
deadline:
last-reviewed:
last-dependency-check:
client-work: false
tags: [project]
---

# <% tp.file.title %>

## Overview
(One or two sentences: what this project is and why it exists.)

## Goals
- (the outcome this project owes, in plain terms)

## Stack
- (languages, services, and tools the project depends on)

## Architecture
(Key structure and decisions, briefly. Detail lives in the ADRs in this folder.)

## Milestones
- <% tp.date.now("YYYY-MM-DD") %>: Started project
- (real dates for real checkpoints: MVP shipped, first demo, launched, paused, archived)

## Deployment
- Live URL:
- Hosting:
- Env setup notes:

## Client context
(Fill this in only when `client-work: true`. Scope agreed, what was delivered,
how communication and timing went. No financial specifics; record the workflow
patterns worth remembering for the next engagement.)

## Known issues / debt
-

## Log
### <% tp.date.now("YYYY-MM-DD") %>
- Started project

## Related
- Tickets: the feature and task notes in this folder, shown on [[Views/Active Work.base]]
- ADRs: none yet
- Snippets used: none yet
- Area:
- Retros: none yet
- Repo:
