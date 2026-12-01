---
name: vault-capture
description: Capture new material into the Inbox and process the Inbox to zero. Use when the owner says remember, note, or capture this, and on the inbox-triage routine. Covers the timestamped capture format and the clarify questions that decide where a capture goes.
---

# Vault capture

Routines served: `inbox-triage`.

## Capture

1. Write the capture to `Inbox/YYYY-MM-DD HHmm <slug>.md` with the
   `idea-capture` template: `type: idea`, `status: new`, `created` today.
2. One thought per note. Split a message with two ideas into two notes.
3. Keep the owner's wording. Do not summarize a capture into different
   claims; context goes below the original text, marked as agent context.
4. Never file a capture anywhere else at capture time.

## Process (inbox to zero)

For each capture, ask in this order and act on the first yes:

1. Actionable in under two minutes? Do it, then mark the capture
   `status: promoted` with `promoted-to` pointing at the result, or
   delete the capture when the owner agrees it is spent.
2. Belongs to a project? Turn it into a feature or task note in that
   project folder, from the matching template, and link the capture's
   replacement in `promoted-to`.
3. Waiting on someone? Make a task with `status: todo` and the person
   named in the body, or a feature with `status: Waiting` and
   `waiting-on` set.
4. Not now, maybe later? Set `status: someday`. Someday items are
   re-examined at the weekly review, not carried silently.
5. Reference worth keeping? Promote it into the Atlas (a knowledge note
   or a literature note) and set `promoted-to`.

## Rules

- Captures older than two days are processed or deleted at the weekly
  review. Nothing ages in the Inbox.
- Filing a capture as a Decision, Person, or Area is proposed to the
  owner first, never done silently (conventions section 5).
- Log each promotion in `System/Log.md`.
