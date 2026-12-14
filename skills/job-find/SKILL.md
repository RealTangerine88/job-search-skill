---
name: job-find
description: >-
  Finds fifty open jobs that match the user, from companies' own careers
  pages and the public job boards companies hire through (Greenhouse, Lever,
  Ashby, SmartRecruiters), scores each one 0 to 100 against profile.md and
  adds them to the tracker. Use for "find me jobs", "find me Marketing
  Manager jobs", "what's open at...". Never reads Indeed, LinkedIn or Glassdoor.
---

# Find fifty jobs that match you

The scripts are in this folder: `~/.claude/skills/job-find/`. If they aren't
there (installed as a plugin), find them:
`find ~/.claude . -path '*job-find/jobfeed.py' 2>/dev/null | head -1`.
Below, `D` is `~/.claude/job-search`.

1. **Profile.** Read `D/profile.md`. Missing? Run `/job-profile` first. If the
   user named a job ("find me Marketing Manager jobs"), use that title too.
2. **Companies.** Start with `D/companies.md` if it has any. Then search the
   web for current openings for the profile's titles on the boards companies
   post to, for example `"marketing manager" site:job-boards.greenhouse.io`,
   and the same for `boards.greenhouse.io`, `jobs.lever.co`,
   `jobs.ashbyhq.com` and `jobs.smartrecruiters.com`. Each result's link
   names the company's board: `.../greenhouse.io/<slug>/...`,
   `jobs.lever.co/<slug>/...`, `jobs.ashbyhq.com/<slug>/...`,
   `jobs.smartrecruiters.com/<slug>/...`. Collect thirty or more. For a
   company you know by name, `python3 jobfeed.py detect "Company Name"`
   finds its board.
3. **Read the boards.** Title words come from the profile's titles:

   ```bash
   python3 ~/.claude/skills/job-find/jobfeed.py fetch greenhouse:<slug> lever:<slug> ashby:<slug> \
     --title "marketing,brand" --days 30 --seen ~/.claude/job-search/jobs.csv \
     --out ~/.claude/job-search/latest.json
   ```

4. **Score and keep the best fifty:**

   ```bash
   python3 ~/.claude/skills/job-find/match.py ~/.claude/job-search/profile.md \
     ~/.claude/job-search/latest.json --top 50 --csv ~/.claude/job-search/matches.csv
   ```

   Fewer than fifty? Add more companies (step 2) and run 3 and 4 again.
5. **Check them** with `/job-check` (`redflags.py` on `latest.json`). Take
   out anything it flags that you can't clear.
6. **Track them:**
   `python3 ~/.claude/skills/job-track/track.py add ~/.claude/job-search/matches.csv`
7. **Show the list:** number, score, title, company, place, the reason, the
   link. Ask which ones get a resume (`/job-resume`), or say "the top ten".

Where jobs come from: companies' own careers pages and the boards they hire
through, which publish their open jobs for anyone to read. Never Indeed,
LinkedIn, Glassdoor, or any site that needs a sign-in to see jobs. For a
company with no public board, open its careers page and read the jobs listed
there.
