---
name: job-track
description: >-
  The job search tracker, jobs.csv: every job, its link, score, the date
  found, where it stands (found, ready, sent, interview, offer, no) and the
  next step. Use for "where am I with my applications", "mark this one as
  sent", "I got an interview at...", "what's next".
---

# Track every job

The tracker is `~/.claude/job-search/jobs.csv`. It opens in any spreadsheet
app. Run `track.py` from this folder (not there?
`find ~/.claude . -path '*job-track/track.py' 2>/dev/null | head -1`):

```bash
T=~/.claude/skills/job-track/track.py
python3 $T counts                  # FOUND 50  READY 12  SENT 8  INTERVIEW 2 ...
python3 $T list --status ready     # what's waiting for the user's yes
python3 $T set 4 interview         # row number from list, or part of the link
python3 $T due                     # sent a week ago, no reply yet
python3 $T note 4 "spoke to Dana, second round Tuesday"
```

When the user tells you something changed ("I got an interview at Notion",
"they said no"), find the row and set it. After each change, say the next
step the tracker shows:

| where it stands | next |
| --- | --- |
| found | `/job-check`, then `/job-resume` and `/job-letter` |
| ready | the user checks the application tab and says yes |
| sent | `/job-followup` a week later if there's no reply |
| interview | `/job-prep`, `/job-mock`, then `/job-thanks` the same day |
| offer | `/job-pay` before answering |
