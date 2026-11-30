---
type: review
id: "<% tp.date.now('YYYYMMDD') %>-<% tp.file.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') %>"
summary:
sensitivity: private
source-type:
date: "<% tp.date.now('YYYY-MM-DD') %>"
period: monthly
tags: [review]
---

# Review: <% tp.date.now("YYYY-MM-DD") %>

## What changed this period
-

## Goals and areas
- (each active goal: progress against its measure; each area: standard held or slipped)

## Decisions to revisit
- (decisions whose revisit-date passed; see [[Views/Decisions.base]])

## Carry forward
- (what the next period inherits: open loops, someday items to promote or drop)
