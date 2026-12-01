---
name: vault-lint
description: Run the vault linter and clear its findings. Use on the lint-patrol routine, after any schema, tag, or conventions change, and before any commit. Covers classifying findings, fixing the mechanical ones, and reporting the rest without weakening the checks.
---

# Vault lint

Routines served: `lint-patrol`.

## Run

`python3 tools/lint_vault.py` from the vault root. The linter checks the
schema, enums, required properties, the tag registry, the English-only
rule, template headings, graph connectivity, secrets, and Bases file
structure (conventions section 15).

## Classify each finding

Mechanical findings have exactly one correct fix. Fix them directly:

- A missing template heading: restore it from the type's template in
  `System/Templates/`, in the template's position, without touching the
  note's existing sections.
- A property with a value outside its enum, when the intended value is
  unambiguous from the note (a lowercase `doing` on a feature is
  `Doing`).
- An isolated note whose project or area is named in its frontmatter:
  add the link.

Judgment findings go to the owner, unfixed, with the note path and the
options:

- An unregistered tag (register it in `System/Tags.md`, rename it to a
  registered one, or drop it).
- An unknown type or a new property (a schema change is the owner's
  call).
- A note with `generated` but no `model`: report it. Never guess which
  model wrote a note after the fact.
- A `sensitivity` value an agent wants to lower: stop. Only the owner
  lowers sensitivity; agents may raise it when a note turns out to hold
  more than its rating suggests.
- A duplicate `id`: report both paths. IDs are never reassigned by an
  agent; the owner decides which note keeps it.
- A note the reachability check cannot find from Home, a MOC, or the
  handoff prompt: propose the hub or relation link from the Schema; the
  owner confirms structural links.
- A note that reads as machine-generated filler: flag it. Rewriting the
  owner's prose is not a lint fix.
- A possible secret: stop, do not print the value, and tell the owner
  which file matched.

## Rules

- Never edit the linter, the schema, or the tag registry to make a
  finding pass. The checks are the standard; the notes conform to them.
- Re-run after fixing. The routine is done at 0 errors; warnings are
  listed in the run's log line for the weekly review.
- Write the result to `System/Log.md`: date, agent, error and warning
  counts, and what was fixed.
- Check `git status` in the same run. A dirty tree older than a day
  means a session ended without its commit; commit the pending work
  with its session's message if the log explains it, otherwise report.
