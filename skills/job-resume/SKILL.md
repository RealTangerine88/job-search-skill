---
name: job-resume
description: >-
  Rewrites the user's resume for one job: their real jobs, dates and results,
  reordered and reworded in the posting's own words, one page, as Word and
  PDF, with a before and after match score. Use for "rewrite my resume for
  this job", "tailor my resume", "make resumes for the top ten".
---

# A resume for each job

`D` is `~/.claude/job-search`. Scripts are in this folder; if not, find them
with `find ~/.claude . -path '*job-resume/fit.py' 2>/dev/null | head -1`.

1. **The two texts.** The master resume is `D/resume.md` (no file? run
   `/job-profile`). The posting: a row from the tracker, a job in
   `D/latest.json` (its id), or a link (read the page).
2. **Before:**

   ```bash
   python3 ~/.claude/skills/job-resume/fit.py ~/.claude/job-search/resume.md ~/.claude/job-search/latest.json --pick <id>
   ```

   (or `fit.py resume.md posting.txt` for a posting saved as text)
3. **Rewrite**, keeping the same jobs, titles, dates and numbers:
   - A two-line summary at the top aimed at this job.
   - Bullets reordered: the ones this posting cares about first.
   - Say what they really did in the posting's words ("lifecycle emails",
     not "the newsletter", if that's what it was).
   - Skills: only ones they have, the posting's first.
   - One page: cut the oldest and weakest lines first.
4. **Never** add a job, title, skill, tool, number, degree or date they
   didn't give you. If the posting asks for something they don't have, list
   it under "can't honestly cover" and ask if they do have it.
5. **Save and score again.** Save to
   `D/resumes/<company>-<job>.md`, run `fit.py` on it, then make the files:

   ```bash
   python3 ~/.claude/skills/job-resume/makedoc.py ~/.claude/job-search/resumes/<company>-<job>.md --pdf
   ```

6. **Show:** the match before and after, what the posting asks for that the
   resume now covers, what it honestly can't, and the file paths. Then
   `/job-letter` for the cover letter.
