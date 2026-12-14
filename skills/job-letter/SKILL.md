---
name: job-letter
description: >-
  Writes a cover letter for one job in the user's own voice (voice.md),
  under 250 words, naming something real from the company's own website.
  Use for "write a cover letter", "cover letter for this job", "a letter
  that sounds like me".
---

# A cover letter that sounds like you

`D` is `~/.claude/job-search`.

1. Read `D/voice.md`, `D/profile.md`, the job's resume in `D/resumes/` (or
   `D/resume.md`) and the posting.
2. Open the company's own website and find one real, recent thing: a
   product, a launch, something they wrote. Note the link.
3. Write it, under 250 words, in their voice:
   - **Why them:** the real thing, in one or two sentences.
   - **Why you:** two results from the resume that match what the posting
     asks for, with their real numbers.
   - **What you'd do** there first, in one sentence.
   - A plain close, signed the way `voice.md` signs off.
   No "I am writing to express my interest", no lines that could go to any
   company.
4. Run the humanizer and fix every hit:

   ```bash
   python3 ~/.claude/skills/job-human/tells.py ~/.claude/job-search/letters/<company>-<job>.md
   ```

5. Save it as `D/letters/<company>-<job>.md` and make the Word and PDF:
   `python3 ~/.claude/skills/job-resume/makedoc.py <that file> --pdf`.
   Show the letter, its word count and the link you used.

Nothing in the letter that isn't true of the user. Leave `[your example]`
where only they can fill it in.
