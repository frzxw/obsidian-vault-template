---
title: "<% tp.file.title %>"
date: "<% tp.date.now('YYYY-MM-DD') %>"
type: retro
id: "<% tp.date.now('YYYYMMDD') %>-<% tp.file.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') %>"
summary:
sensitivity: private
source-type:
project: "[[Project Name]]"
tags: [retro]
---

# Retro: <% tp.file.title %>

## What went well
-

## What did not
-

## What changes
- (each change becomes a task or a ticket on the project board, not a wish)

## Related
- Project: [[Project Name]]
- Period reviewed: (daily and review notes this retro draws on)
