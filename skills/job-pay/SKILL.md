---
name: job-pay
description: >-
  The pay range for a job, from the posting and public pay data, what to ask
  for, and the email if the user counters an offer. Use for "what does this
  job pay", "what should I ask for", "I got an offer", "help me negotiate".
---

# What it pays, and what to ask for

1. **The posting's range.** Many postings list it (more and more places
   require it by law). `jobfeed.py` keeps it in `pay_min` and `pay_max`; if
   not there, read the posting.
2. **Public pay data** for the title and the city: government wage data
   (in the US, the Bureau of Labor Statistics wage tables), and for tech
   jobs, public pay sites. Give each number with its source and year.
3. **What to ask for:** a number inside the range, higher when the user meets
   most of what the posting asks for. Say why in one line. Compare it to the
   `pay_floor` in `profile.md`.
4. **An offer?** Ask for its details (base, bonus, equity, start date,
   benefits). Write the counter email in the user's voice: thanks, the number,
   one reason (a real result), still keen. Save it as a draft
   (`~/.claude/job-search/drafts/<company>-offer.md`, or the email connector's
   drafts). Never send it.
5. Update the tracker if there's an offer:
   `python3 ~/.claude/skills/job-track/track.py set <row> offer`.

Every figure gets a source. No source, no number. This is information, not
financial or legal advice.
