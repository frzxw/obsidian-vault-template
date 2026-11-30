---
type: decision
id: "<% tp.date.now('YYYYMMDD') %>-<% tp.file.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') %>"
summary:
sensitivity: private
source-type:
confidence:
date: "<% tp.date.now('YYYY-MM-DD') %>"
status: pending
owner:
revisit-date:
tags: [decisions]
---

# <% tp.file.title %>

## Context
> What situation forces a decision now?

## Decision
> What was decided, in one or two sentences.

## Decision Owner
(Who decided, and who was consulted.)

## Consequences
> What becomes easier or harder as a result?

## Revisit Trigger
(What condition reopens this decision. Mirror it in `revisit-date` above.)
