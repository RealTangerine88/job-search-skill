---
name: job-profile
description: >-
  Starts the job search: reads the user's resume (PDF or Word), asks five
  questions and saves profile.md, resume.md and voice.md, which every other
  job-* skill reads. Use for "here's my resume", "set up my job search",
  "update my profile", or when another job-* skill finds no profile.
---

# Your profile

Everything lives in `~/.claude/job-search/` (make it if it's missing):

| file | what's in it |
| --- | --- |
| `resume.md` | the master resume, in the user's own words. Never invent anything in it. |
| `profile.md` | the jobs they want, where, pay floor, skills, deal-breakers, form answers |
| `voice.md` | how they write |
| `companies.md` | their list for the morning run (`/job-morning`) |
| `jobs.csv` | the tracker (`/job-track`) |
| `resumes/`, `letters/`, `drafts/`, `prep/` | what the other skills make |

1. **Resume.** Ask for it if it wasn't given. Read it (a PDF you can read
   directly; for a `.docx`, `textutil -convert txt -stdout file.docx` on a
   Mac, or unzip `word/document.xml`). Save it as `resume.md` in Markdown:
   `# Name`, a contact line, `## Experience` with one bullet per result,
   `## Skills`, `## Education`. Keep every word that was theirs. Show it.
2. **Five questions**, one message, numbered:
   1. Which jobs do you want next? (two or three titles)
   2. Where: which cities, or remote?
   3. The lowest yearly pay you'd take?
   4. Anything you won't do? (commission only, travel, night shifts...)
   5. Can you work there without visa sponsorship, and when could you start?
3. **profile.md.** Fill in `profile-template.md` (in this folder) from the
   resume and the answers. `skills:` lists only skills the resume shows.
   `level:` is intern, junior, mid, senior or lead. Keep the `key: a, b, c`
   shape: the matcher reads it. Show it and save it.
4. **Voice.** Ask for two or three things they wrote themselves: emails, an
   old cover letter, posts. Fill in `voice-template.md` from them and save it
   as `voice.md`. If they have nothing, write it from the resume and say so.
5. Tell them what's next: `/job-find` for fifty jobs that match, or
   `/job-morning` for the every-morning run.

Never add a job, title, skill, number, degree or date they didn't give you.
Try the skills on `example-resume.md` (a made-up person) if they want to see
it work first.
