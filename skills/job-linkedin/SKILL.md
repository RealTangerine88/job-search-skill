---
name: job-linkedin
description: >-
  Rewrites the user's LinkedIn headline and About section for the jobs they
  want, as text to paste in themselves. Never signs in to LinkedIn. Use for
  "fix my LinkedIn", "rewrite my headline", "LinkedIn About section".
---

# Your LinkedIn, for the jobs you want

1. Ask the user to paste their current headline and About section (or say
   they have none). Read `~/.claude/job-search/profile.md`, `resume.md` and
   `voice.md`.
2. **Three headlines**, under 220 characters each: the job they want, the
   thing they're best at, one real result. Plain words, no strings of
   buzzwords.
3. **About**, under 2,000 characters, in their voice: the first two lines
   say what they do and for whom (that's all people see before "see more");
   then two or three real results; then what they're looking for next.
4. Run `/job-human` on it.
5. Hand it over to paste in themselves, and the top five skills to list from
   `profile.md`.

Text only: never sign in to LinkedIn, never open it in Chrome, never post or
message anyone there.
