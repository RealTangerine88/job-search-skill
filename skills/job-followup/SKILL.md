---
name: job-followup
description: >-
  Writes the follow-up email for every application that's had no reply for a
  week, saved as a draft for the user to send. Use for "follow up on my
  applications", "they haven't replied", "write a follow-up email".
---

# Your follow-up email after a week

1. Find what's due (sent seven days ago or more, still no reply):

   ```bash
   python3 ~/.claude/skills/job-track/track.py due
   ```

   Ask the user if any of them did reply; set those first with `/job-track`.
2. **Who to write to:** the email address on the posting, or the person the
   user applied to or spoke with. Never guess an address. If there's none,
   say so: the follow-up can go through the company's careers contact form or
   to a recruiter the user finds there themselves.
3. **Write it** in the user's voice (`~/.claude/job-search/voice.md`), 80 to
   120 words: the job and the date they applied, one line on why they fit (a
   real result), one line that they're still keen, a plain close.
   Subject: `Following up on the <job title> role`.
4. **Save it as a draft.** If an email connector (Gmail or Outlook) is
   connected, make a draft there and never send it. Otherwise save it to
   `~/.claude/job-search/drafts/<company>-followup.md` and show it, ready to
   paste.
5. Note it: `python3 ~/.claude/skills/job-track/track.py note <row> "follow-up drafted" --next "send the follow-up draft"`

One follow-up per application. If there's still no reply a week after that,
mark it `no` and move on.
