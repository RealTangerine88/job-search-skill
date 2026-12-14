---
name: job-human
description: >-
  The humanizer: finds the words that make a cover letter, application answer
  or email sound machine-written and rewrites them plainly in the user's own
  voice. Use for "make this sound like me", "does this sound robotic", and on
  everything the other job-* skills write.
---

# Make it sound like you

1. Save the text to a file if it isn't one, then run:

   ```bash
   python3 ~/.claude/skills/job-human/tells.py letter.md
   ```

   (`--strict` also flags softer words. Not there?
   `find ~/.claude . -path '*job-human/tells.py' 2>/dev/null | head -1`.)
2. Fix every hit the way the checker says, then read the whole thing against
   `~/.claude/job-search/voice.md`:
   - Their words, not formal ones. Short sentences.
   - Every claim has its real example or number.
   - No sentence that could go to any company.
   - At most one exclamation mark, and no long dashes in pairs.
3. Run the checker again until it's clean. Show the clean text and what
   changed.

Keep the meaning and every fact. Don't add any.
