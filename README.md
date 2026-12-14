# Job search skill for Claude

Fifteen Claude skills that run your job search with you. Hand Claude your
resume and tell it the job you want: it finds fifty jobs that match you,
rewrites your resume for each one, and writes a cover letter that sounds like
you. It also fills in each application for you to check, practices the
interview with you, and writes your follow-up email if they don't reply in a
week.

Free. No sign-up, no API key. **Nothing is sent until you say yes:** every
application stops at its Submit button, and every email is a draft.

## Install in 30 seconds

1. Open the **Claude desktop app**, click **Code** and pick any folder.
   (The Code tab needs Claude Pro or higher.)
2. Paste the link and say **install this skill**:

   ```
   https://github.com/pedrambuilds/job-search-skill
   install this skill
   ```

3. Start a new Code chat, type `/job-profile` and give it your resume.

It has to be the **Code** tab: pasting the link into a normal chat installs
nothing.

### The trick: every morning at eight

Tell Claude twenty companies you'd love to work for. Then say:

> Every morning at eight, check these companies for new jobs that fit me,
> rewrite my resume for each one, and fill in the application, but don't send
> anything until I say yes.

`/job-morning` saves the companies, finds each one's job board, and makes a
scheduled task in the Claude desktop app that runs every morning at eight.
Each run checks those companies for jobs posted since the last run, keeps the
ones that fit you, rewrites your resume and writes a letter for each, and
fills in each application in Chrome. Then it stops: every application waits
at its Submit button for your yes.

It needs Chrome connected (in Claude, **Customize, then Connectors**), and
the computer on with the Claude app open at that time.

### Where the jobs come from

Companies' own careers pages, and the job boards companies hire through:
Greenhouse, Lever, Ashby and SmartRecruiters publish every company's open
jobs for anyone to read. Never Indeed, LinkedIn or Glassdoor.

```bash
python3 skills/job-find/jobfeed.py detect "Notion"
python3 skills/job-find/jobfeed.py fetch ashby:notion greenhouse:stripe --title marketing --out jobs.json
python3 skills/job-find/match.py skills/job-profile/profile-template.md jobs.json --top 50
```

Plain Python 3, no installs. The scripts only read public job lists and send
nothing about you anywhere.

### For Claude: what "install this skill" means

Copy the fifteen `skills/job-*` folders into `~/.claude/skills/`. On a Mac,
Linux, or Windows with Git Bash:

```bash
mkdir -p ~/.claude/skills && d="$(mktemp -d)" && curl -fsSL https://github.com/pedrambuilds/job-search-skill/archive/refs/heads/main.tar.gz | tar -xz -C "$d" && cp -R "$d"/job-search-skill-main/skills/job-* ~/.claude/skills/ && rm -rf "$d" && ls -d ~/.claude/skills/job-*
```

That lists fifteen folders. Then tell the user the skills show up in a
**new** Code chat, that the scripts need Python 3 (`python3 --version`), that
`/job-apply` and the morning run need Chrome connected under Customize, then
Connectors, and to start with `/job-profile` and their resume.

To remove everything: `rm -rf ~/.claude/skills/job-* ~/.claude/job-search`
(the second folder holds your profile, resumes and tracker).

**As a plugin**, inside Claude Code: `/plugin marketplace add
pedrambuilds/job-search-skill`, then `/plugin install
job-search@job-search-skill`.

## The fifteen

| command | what it does |
| --- | --- |
| `/job-profile` | Reads your resume, asks five questions, and saves your profile and your voice. Start here. |
| `/job-find` | Finds fifty jobs that match you and scores each one out of 100, with the reason. |
| `/job-check` | Keeps fake and risky postings off the list. |
| `/job-resume` | Rewrites your resume for each job in the posting's own words: one page, Word and PDF. |
| `/job-letter` | A cover letter under 250 words that sounds like you. |
| `/job-apply` | Fills in each application in Chrome for you to check, and stops before Submit. |
| `/job-track` | Every job, where it stands and what's next, in one spreadsheet. |
| `/job-followup` | Your follow-up email if they don't reply in a week, as a draft. |
| `/job-prep` | The ten questions you'll most likely get, with answers from your real experience. |
| `/job-mock` | Practices the interview with you: a score out of ten after each answer. |
| `/job-pay` | What the job pays, what to ask for, and the email if you counter. |
| `/job-thanks` | A thank-you note the same day as each interview. |
| `/job-linkedin` | Rewrites your LinkedIn headline and About section for you to paste in. |
| `/job-morning` | **The trick.** Checks your companies every morning and has each application waiting for your yes. |
| `/job-human` | **The humanizer.** Makes your letters and emails sound like you wrote them. |

## What it won't do

- **Send anything for you.** Applications stop at Submit; emails are drafts.
  It sends only after you say yes.
- **Make things up.** It never adds a job, title, skill, number or date to
  your resume that you didn't give it.
- **Sign in for you.** It never makes accounts, types a password or gets past
  a CAPTCHA: if a site asks, you do that part.
- **Touch Indeed, LinkedIn or Glassdoor.** Not affiliated with any job site or
  company named here.

## License

MIT. See [LICENSE](LICENSE).
