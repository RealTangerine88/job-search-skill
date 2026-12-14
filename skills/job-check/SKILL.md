---
name: job-check
description: >-
  Keeps fake and risky job postings off the list: asks for money or bank
  details, interviews only by chat app, a personal email address, no real
  company website, the same job open for months. Use for "is this job real",
  "check these postings", and inside /job-find and /job-morning.
---

# Check a posting is real

1. Run the checker on the jobs (a `jobfeed.py` JSON file, or one posting
   saved as text):

   ```bash
   python3 ~/.claude/skills/job-check/redflags.py ~/.claude/job-search/latest.json
   ```

   (Not there? `find ~/.claude . -path '*job-check/redflags.py' 2>/dev/null | head -1`.)
2. For each flagged job, and for any job not found on a company board:
   - Is it on the company's own website, on its careers page?
   - Does the recruiter's email end in the company's own domain?
   - Is the pay believable for the title and place?
3. Tell the user, per job: **keep**, **look closer** (and why), or **drop**.
   Drop it from the tracker with
   `python3 ~/.claude/skills/job-track/track.py set <row> no --note "red flag: ..."`.

A flag is a reason to look closer, not proof, and a clean result isn't proof
either. Never send money, bank details or ID numbers before a written offer
from a company you've checked.
