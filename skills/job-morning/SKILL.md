---
name: job-morning
description: >-
  The every-morning run: a scheduled task in the Claude desktop app that
  checks the user's list of companies for new jobs that fit them, rewrites
  the resume and fills in the application for each one, and leaves every
  application waiting for a yes. Use for "every morning at eight, check these
  companies...", "check these companies every day", "set up the morning run".
---

# Every morning at eight

`D` is `~/.claude/job-search`. Scripts: `~/.claude/skills/job-find/` (not
there? `find ~/.claude . -path '*job-find/jobfeed.py' 2>/dev/null | head -1`).

1. **Profile.** `D/profile.md` must exist; if not, run `/job-profile` first.
2. **The companies.** Ask for the companies they'd love to work for if they
   haven't named them (twenty is a good start; any number works). For each:

   ```bash
   python3 ~/.claude/skills/job-find/jobfeed.py detect "Company Name"
   ```

   Check the example link really is that company, then save one line per
   company in `D/companies.md`, shaped like `companies-template.md` (in this
   folder): `- Name  greenhouse:slug`. No public board? Find its careers page
   and save `- Name  https://its/careers/page` instead. Show the list.
3. **Try it once now**, so they see what a run gives:

   ```bash
   python3 ~/.claude/skills/job-find/jobfeed.py companies ~/.claude/job-search/companies.md \
     --seen ~/.claude/job-search/jobs.csv --out ~/.claude/job-search/morning.json
   ```

4. **The time.** Eight in the morning, their own time, unless they said
   another.
5. **Make the scheduled task.** Read `run.md` (in this folder) and use its
   whole text as the task's prompt. If you have the scheduled tasks tool
   (`create_scheduled_task`), call it: task id `job-search-morning`, title
   "Job search: every morning", cron `0 8 * * *` (their local time; change
   the hour if they chose another). If you don't have it, show the prompt and
   tell them to add it as a daily scheduled task in the Claude desktop app at
   that time.
6. **Tell them** how it runs:
   - It runs while the computer is on and the Claude app is open; if the app
     was closed, it runs when the app opens next.
   - Filling in forms needs Chrome connected (Customize, then Connectors),
     and Claude allowed on those careers sites, so it doesn't stop to ask on
     each one.
   - Nothing is ever sent: each morning ends with a summary and the
     applications waiting in Chrome tabs for their yes.

To stop it, delete the "Job search: every morning" task in the app.
