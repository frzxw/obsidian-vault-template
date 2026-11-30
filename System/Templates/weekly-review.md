---
type: review
id: "<% tp.date.now('YYYYMMDD') %>-<% tp.file.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') %>"
summary:
sensitivity: private
source-type:
date: "<% tp.date.now('YYYY-MM-DD') %>"
period: weekly
tags: [review]
---

# Weekly Review: <% tp.date.now("YYYY-MM-DD") %>

## Clear
- [ ] Inbox processed to zero (actionable? two minutes? project, waiting, someday, or reference?)
- [ ] Imports skimmed; anything durable promoted into the Atlas with a source link
- [ ] Daily notes of the week complete

## Review
- [ ] Every active project holds at least one next action (status Next or Doing)
- [ ] Waiting items chased; `waiting-on` still accurate
- [ ] Decisions with a passed revisit-date checked
- [ ] Someday ideas: promote, keep, or drop, none left unexamined
- [ ] Calendar of the coming week scanned against goals

## Reflect
- Wins:
- Friction:
- One change for next week:

## Handoff
- [ ] [[NEXT SESSION PROMPT]] rewritten
- [ ] Lint run and result logged in [[Log]]
