#!/usr/bin/env python3
"""Look for the signs of a fake or risky job posting before you apply.

  python3 redflags.py jobs.json          every job in a jobfeed.py file
  python3 redflags.py posting.txt        one posting saved as text

A flag is a reason to look closer, not proof. A clean result isn't proof
either: still check the job is on the company's own careers page.
Plain Python 3, nothing to install.
"""
import json
import re
import sys
from datetime import date

FLAGS = [
    (r"\b(pay|paid|fee|deposit|purchase|buy)\b.{0,40}\b(training|starter kit|equipment|background check|application)\b",
     "asks you to pay for something before you start"),
    (r"\b(we will|we'll|will)\s+(send|mail)\s+you\s+a\s+(check|cheque)\b|\bdeposit (the|a) (check|cheque)\b",
     "sends you a check to deposit (a common scam)"),
    (r"\b(buy|buying|purchase|purchasing|send|sending)\b.{0,40}\bgift ?cards?\b"
     r"|\bgift ?cards?\b.{0,40}\b(buy|buying|purchase|purchasing|send|sending)\b"
     r"|\b(pay|paying|paid|payment)\b.{0,20}\b(with|in|via|by|using)\b.{0,10}\bgift ?cards?\b"
     r"|\bgift ?cards?\b.{0,20}\b(as|for) payment\b",
     "asks you to buy, send, or pay with gift cards"),
    (r"\b(bitcoin|crypto(currency)?|usdt|wire transfer|western union|moneygram|zelle)\b", "mentions crypto or money transfers"),
    (r"\b(interview|chat|contact)\w*\b.{0,40}\b(telegram|whatsapp|signal|text message|google chat|hangouts)\b",
     "interviews by chat app or text only"),
    (r"\b(social security|ssn|bank account|routing number|credit card)\b.{0,60}\b(before|to apply|application|immediately)\b",
     "wants bank or ID details before an offer"),
    (r"\b[\w.+-]+@(gmail|yahoo|outlook|hotmail|aol|icloud)\.com\b", "the contact is a personal email address"),
    (r"\b(reship|reshipping|package forwarding|receive packages)\b", "package reshipping (a common scam)"),
    (r"\bno (experience|interview) (needed|necessary|required)\b.{0,80}\$\s?\d{3,}", "big pay with no experience or interview"),
    (r"\$\s?\d[\d,]*\s*(per|a|/)\s*(day|week)\b.{0,40}\b(from home|part[- ]time)\b", "big weekly pay for part-time work from home"),
    (r"\b(urgent(ly)?|immediate(ly)?) (hire|hiring|start)\b.{0,60}\b(no|without) (interview|experience)\b", "hiring at once with no interview"),
]


# Real companies warn about scams in their postings ("we will never ask you to pay a fee").
# A match right after words like these is that warning, not a red flag.
NEGATED = re.compile(r"\b(never|not|won't|will not|don't|do not|doesn't|does not|no one|nobody|beware|scam|fraud)\b[^.]{0,80}$")


def check(text, posted=""):
    found = []
    low = (text or "").lower()
    for pat, why in FLAGS:
        for m in re.finditer(pat, low, re.S):
            if not NEGATED.search(low[max(0, m.start() - 100):m.start()]):
                found.append(why)
                break
    if posted:
        try:
            age = (date.today() - date.fromisoformat(posted)).days
            if age > 90:
                found.append(f"open for {age} days: it may be filled, or always open")
        except ValueError:
            pass
    return found


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    path = sys.argv[1]
    if path.endswith(".json"):
        with open(path, encoding="utf-8") as f:
            jobs = json.load(f)
    else:
        with open(path, encoding="utf-8", errors="ignore") as f:
            jobs = [{"title": path, "company": "", "text": f.read()}]
    flagged = 0
    for i, j in enumerate(jobs, 1):
        got = check(j.get("title", "") + "\n" + j.get("text", ""), j.get("posted", ""))
        if got:
            flagged += 1
            print(f"{i:>3}. {j.get('title')}" + (f" at {j['company']}" if j.get("company") else ""))
            for g in got:
                print(f"       - {g}")
    print(f"{flagged} of {len(jobs)} postings have something to look at." if flagged else f"No red flags in {len(jobs)} postings.")


if __name__ == "__main__":
    main()
