# Install: from clone to a running vault

You are an AI agent installing this template for its owner. Work through
the steps in order. Ask the owner only the three questions in step 3.
Decide everything else from `AGENTS.md` and `System/conventions.md`, and
say what you decided in the final report.

## 1. Get the vault

- If the current folder is already this template (it contains
  `System/conventions.md` and `.agents/`), work here.
- Otherwise clone `https://github.com/frzxw/obsidian-vault-template`
  into the folder the owner confirms, default `~/obsidian-vault`, and
  work inside the clone.
- If the clone's git remote `origin` still points at the template
  repository, remove it (`git remote remove origin`). The owner adds
  their own remote later; nothing may be pushed to the template repo.

## 2. Read the rules

Read, in order: `AGENTS.md`, `System/conventions.md`, `.agents/README.md`,
`.agents/agents.md`, `.agents/scheduler/routines.yaml` and
`.agents/scheduler/routines.md`. Do not read the whole vault.

## 3. Ask three questions, then stop asking

1. What should the vault call you? (a name or call name, for Memory)
2. Your timezone looks like `<detected timezone>`. Use it for all
   routine times? 
3. Keep the default routine times from `routines.yaml`, or shift them?
   (default: keep)

Record the answers. The timezone goes to the scheduler in step 6, the
name goes to step 4, and shifted times replace the cron values at
install time only; `routines.yaml` keeps the defaults and the shift is
noted in `System/Log.md`.

## 4. Register and personalize

1. Add your row to `System/Agents.md`: your product ID (for example
   `agent:Muse`), a one-line scope, today's date.
2. In `System/Memory/about-the-owner.md`, fill in the name from step 3.
   Leave the rest of the scaffold as it is; the owner grows it through
   use, not through an interview.
3. Rewrite `NEXT SESSION PROMPT.md` to say this is a fresh vault, the
   install is done, and the first real session starts with the daily
   note and one capture.

## 5. Install the skills

The seven skills live in `.agents/skills/`, one folder per skill, in the
Agent Skills format.

- **Codex**: nothing to do. Codex discovers `.agents/skills/` in place.
- **Claude Code**: copy the seven skill folders into `.claude/skills/`
  inside the vault, so the skills travel with the vault. If the owner
  prefers them in every project, use `~/.claude/skills/` instead and
  say which one you chose in the report.
- **Gemini CLI**: copy the seven skill folders into `.gemini/skills/`
  inside the vault.
- **Any other host**: if your host discovers skills in a different
  directory, copy the folders there. If it has no skill system, keep
  `.agents/skills/` as the canonical copy and read the matching
  `SKILL.md` at the start of each routine run.
- Verify: name one skill you can now load (for example `vault-daily`)
  and its trigger. A skill you cannot load is not installed.

## 6. Install the routines

Install all ten timed routines from `.agents/scheduler/routines.yaml`,
plus remember the one event routine (session handoff, from the
`vault-session` skill). Each routine's prompt is the template in
`routines.md`, with the skill name and routine ID filled in.

- **Claude Code**: one scheduled task (cron) per routine.
- **Codex**: one automation per routine.
- **Gemini CLI and other CLI hosts**: one entry per routine in the
  operating system scheduler (cron, Task Scheduler, or launchd) that
  runs the host CLI in the vault folder with the routine prompt.
- **No scheduler available**: say so in the report. The routines then
  run through the session skill: the next interactive session runs
  each missed routine once, in date order.

Verify by listing the created tasks back from the scheduler and
matching every routine ID in `routines.yaml` to one live entry. An
unmatched routine is not installed.

## 7. First run and checks

1. Run the vault-daily skill once: today's daily note exists at
   `Calendar/Daily/YYYY-MM-DD.md` with a Focus draft.
2. Run `python3 tools/lint_vault.py`. It must end at 0 errors. Fix
   mechanical findings; report the rest.
3. Install pre-commit (`pip install pre-commit`) and run
   `pre-commit install`, so the vault-lint hook from
   `.pre-commit-config.yaml` checks the vault before every commit.
4. Append the install lines to `System/Log.md` (registration, skills,
   routines, timezone, any time shift).
5. Commit everything with the message `chore: initialize vault`.
   There is no remote yet (step 1), so nothing is pushed.

## 8. Report

End with exactly this shape, filled in:

```text
Installed by: <your product ID, as registered in System/Agents.md>
Skills: 7 installed at <path>; verified loadable: <one skill name>
Routines: <n> of 10 scheduled in <host scheduler name>, times in
  <timezone>; event routine: session handoff (manual, via vault-session)
Daily note: Calendar/Daily/<today>.md created
Lint: PASS, 0 errors (<w> warnings)
Git: local only. To back this vault up on your own GitHub, create an
  empty repo and say: add my remote <url>
Needs your decision: <list, or "none">
```

Then stop. The vault runs itself from here: the routines keep it
filled, and any future session starts from `NEXT SESSION PROMPT.md`.
