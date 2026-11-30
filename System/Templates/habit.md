---
type: habit
id: "<% tp.date.now('YYYYMMDD') %>-<% tp.file.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') %>"
summary:
sensitivity: private
source-type:
title: "<% tp.file.title %>"
status: active
cadence: daily
area:
started: "<% tp.date.now('YYYY-MM-DD') %>"
tags: []
---

# <% tp.file.title %>

## The habit
- Cue: (what triggers it)
- Action: (the smallest version that counts)
- Reward: (what makes it stick)

## Tracking
Daily check-offs live in the daily notes. Measured results, when they matter,
become `log` notes in `Atlas/Logs/`.
