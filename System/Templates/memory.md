---
type: memory
id: "<% tp.date.now('YYYYMMDD') %>-<% tp.file.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') %>"
summary:
sensitivity: private
source-type:
confidence:
category: thread
created: "<% tp.date.now('YYYY-MM-DD') %>"
updated: "<% tp.date.now('YYYY-MM-DD') %>"
valid-as-of: "<% tp.date.now('YYYY-MM-DD') %>"
valid-until:
verified-at:
---

# <% tp.file.title %>

(Durable facts only, one line per fact. Momentary state belongs in the daily note.
When a fact stops being true, edit it in place and log the change in [[Log]].)
