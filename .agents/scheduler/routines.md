# Scheduler ruleset

`routines.yaml` in this folder is the source of truth for which routines
should exist. This file holds the rules every routine runs under, and
how to install the routines on each agent platform.

## The shared contract

Every routine, on every platform, runs under these rules:

1. **Idempotent.** Running a routine twice changes nothing the second
   time. The daily-note-open routine creates the note only when it is
   missing; the close routine completes sections without duplicating
   them.
2. **Lint-gated.** A routine that writes ends by running
   `python3 tools/lint_vault.py`. It commits only on 0 errors. On a red
   linter it fixes what is mechanical, reports the rest, and commits
   nothing.
3. **One log line.** Every run appends one line to `System/Log.md`:
   time, agent ID, routine ID, outcome in a few words. A routine with
   nothing to do logs "no changes" and stops. Silence in the log means
   the routine did not run.
4. **Quiet by default.** A routine does not message the owner about a
   normal run. It speaks only on a judgment finding, a possible secret,
   a sync conflict, or three failed runs in a row.
5. **Stop on conflict.** A sync or git conflict ends the run at once.
   Nothing is auto-merged, ever (conventions section 11).
6. **No destructive actions.** No routine deletes notes, archives
   notes, reorganizes folders, or sends anything outside the vault.
   Those stay interactive decisions.
7. **Missed runs run once.** When the host wakes after being off, it
   runs each missed routine once, in date order, and does not backfill
   duplicates. A missed weekly review is written late and dated for
   the week it covers.
8. **Owner's timezone.** Cron times in `routines.yaml` are wall-clock
   times in the owner's local timezone. The host converts.

## Installing the routines

The pattern is the same on every platform: create one scheduled task
per routine whose prompt is:

```text
Open the vault at <path>. Read AGENTS.md and System/conventions.md.
Run the <skill> skill from .agents/skills/<skill>/SKILL.md for the
<routine-id> routine defined in .agents/scheduler/routines.yaml.
Follow the shared contract in .agents/scheduler/routines.md: log the
run in System/Log.md, run the linter, and commit only when it passes.
```

Platform notes:

- **Claude Code**: create one scheduled task (cron) per routine with
  the prompt above. The skills in `.agents/skills/` can also be copied
  to `.claude/skills/` when the host only discovers them there.
- **OpenAI Codex**: create one automation per routine with the prompt
  above. Codex discovers skills in `.agents/skills/` directly.
- **Gemini CLI**: schedule the prompt above with the operating system's
  scheduler (cron, Task Scheduler, launchd) calling the CLI in the
  vault directory. `GEMINI.md` at the root already points at the
  rulebook.
- **Any other agent host with cron and a CLI**: the generic pattern is
  one crontab line per routine that invokes the agent in the vault
  directory with the prompt above. If the host has no scheduler, the
  routines degrade to the session skill: the next interactive session
  runs the missed ones once, in date order.
- **GitHub Actions**: only the lint routine makes sense remotely. The
  shipped workflow (`.github/workflows/vault-lint.yml`) already runs it
  on every push and pull request; vault-writing routines need the
  owner's devices and stay local.

## Changing the ruleset

Edit `routines.yaml`, then reinstall the changed routines on the host.
The file is the record of what should be scheduled; a routine that
exists on a host but not in the file gets removed at the next install
pass, and the removal is logged. The owner can pause any routine by
telling the agent; the agent disables it on the host and notes the
pause in `System/Log.md`.
