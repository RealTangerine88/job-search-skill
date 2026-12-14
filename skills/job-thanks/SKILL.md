---
name: job-thanks
description: >-
  A thank-you note the same day as each interview, naming something that was
  said in it, saved as a draft. Use for "write a thank-you note", "I just had
  my interview", "thank-you email to...".
---

# A thank-you note the same day

1. Ask, in one message: who they met (names), one thing that was said that
   stuck with them, and anything they wish they'd said.
2. Write it in their voice (`~/.claude/job-search/voice.md`), 80 to 120
   words, one note per person: thanks for the time, the thing that was said
   and why it matters to them, one line that answers what they wish they'd
   said, a plain close.
3. Run `/job-human` on it.
4. Save it as a draft: in the email connector's drafts if one is connected,
   otherwise `~/.claude/job-search/drafts/<company>-thanks.md`. Never send it.
5. Note it in the tracker:
   `python3 ~/.claude/skills/job-track/track.py note <row> "thank-you drafted"`.

No made-up details: if they don't remember something specific, write it
without one.
