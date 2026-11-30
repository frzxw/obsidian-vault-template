---
date: "<% tp.date.now('YYYY-MM-DD') %>"
type: daily
id: "<% tp.date.now('YYYYMMDD') %>-<% tp.file.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') %>"
summary:
sensitivity: private
source-type:
tags: [daily]
---

## <% tp.date.now("dddd, MMMM D YYYY") %>

## Focus today
- (one to three lines; these are what the day is for)

## Log
- **HH:MM** (session or event, what happened, links to the notes it touched)

## Done
- [ ] (checked means finished, not merely started)

## Blockers
- (none, or the blocker and who can clear it)

## Open loops
- (anything left hanging, with the note or person who owns the next step)

## Tomorrow
- (the first move of the next day, written while today is still clear)
