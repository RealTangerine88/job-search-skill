#!/usr/bin/env python3
"""Your job search in one file: every job, where it stands, and what's next.

  python3 track.py add matches.csv            jobs from match.py, as "found"
  python3 track.py set 4 ready                row 4 (or part of its id) is ready to send
  python3 track.py set 4 sent                 you sent it: the follow-up date is set a week out
  python3 track.py list [--status sent]
  python3 track.py due                        sent a week ago or more, no reply: time to follow up
  python3 track.py counts                     how many found, ready, sent, interview, offer, no
  python3 track.py note 4 "followed up 21 Dec" --next "wait for a reply"

The file is ~/.claude/job-search/jobs.csv (or --file). It opens in any
spreadsheet app. Plain Python 3, nothing to install.
"""
import argparse
import csv
import os
import sys
from datetime import date, timedelta

FILE = os.path.expanduser("~/.claude/job-search/jobs.csv")
COLS = ["id", "company", "title", "location", "url", "score", "found", "status", "sent", "next", "note"]
STATUSES = ["found", "ready", "sent", "interview", "offer", "no"]
NEXT = {
    "found": "check the posting, then /job-resume",
    "ready": "check the application tab, then say yes to send",
    "interview": "/job-prep, /job-mock, then /job-thanks the same day",
    "offer": "/job-pay before you answer",
    "no": "",
}


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return [{c: r.get(c, "") for c in COLS} for r in csv.DictReader(f)]


def save(path, rows):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def find(rows, key):
    if key.isdigit() and 1 <= int(key) <= len(rows):
        return rows[int(key) - 1]
    hits = [r for r in rows if key.lower() in (r["id"] + " " + r["url"]).lower()]
    if len(hits) == 1:
        return hits[0]
    sys.exit(f"'{key}' matches {len(hits)} jobs. Use the row number from 'list'.")


def show(rows, all_rows):
    for r in rows:
        n = all_rows.index(r) + 1
        extra = f"  sent {r['sent']}" if r["sent"] else ""
        print(f"{n:>4}. [{r['status']:<9}] {r['score'] or '':>3}  {r['title']} at {r['company']}{extra}")
        if r["next"]:
            print(f"        next: {r['next']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=FILE)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("csv", help="matches.csv from match.py")
    p = sub.add_parser("set")
    p.add_argument("job", help="row number from 'list', or part of the job's id or link")
    p.add_argument("status", choices=STATUSES)
    p.add_argument("--note", default="")
    p = sub.add_parser("list")
    p.add_argument("--status", choices=STATUSES)
    p = sub.add_parser("due")
    p.add_argument("--days", type=int, default=7, help="follow up this many days after sending (default 7, a week)")
    sub.add_parser("counts")
    p = sub.add_parser("note")
    p.add_argument("job")
    p.add_argument("text")
    p.add_argument("--next", default=None, help="change the next step too")
    a = ap.parse_args()

    rows = load(a.file)
    today = date.today()
    if a.cmd == "add":
        have = {v for r in rows for v in (r["id"], r["url"]) if v}
        added = 0
        with open(a.csv, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                jid, url = r.get("id") or "", r.get("url") or ""
                if (jid and jid in have) or (url and url in have):
                    continue
                rows.append({**{c: r.get(c, "") for c in COLS}, "found": today.isoformat(), "status": "found",
                             "sent": "", "next": NEXT["found"], "note": r.get("why", "")})
                if jid:
                    have.add(jid)
                if url:
                    have.add(url)
                added += 1
        save(a.file, rows)
        print(f"added {added} new jobs ({len(rows)} in {a.file})")
    elif a.cmd == "set":
        r = find(rows, a.job)
        r["status"] = a.status
        if a.status == "sent":
            r["sent"] = today.isoformat()
            r["next"] = f"follow up on {(today + timedelta(days=7)).isoformat()} if there's no reply (/job-followup)"
        else:
            r["next"] = NEXT[a.status]
        if a.note:
            r["note"] = a.note
        save(a.file, rows)
        print(f"{r['title']} at {r['company']}: {a.status}. Next: {r['next'] or 'nothing'}")
    elif a.cmd == "list":
        show([r for r in rows if not a.status or r["status"] == a.status], rows)
    elif a.cmd == "due":
        cut = (today - timedelta(days=a.days)).isoformat()
        due = [r for r in rows if r["status"] == "sent" and r["sent"] and r["sent"] <= cut]
        if not due:
            print(f"Nothing to follow up: no application has waited {a.days} days without a reply.")
        show(due, rows)
    elif a.cmd == "note":
        r = find(rows, a.job)
        r["note"] = (r["note"] + " | " if r["note"] else "") + a.text
        if a.next is not None:
            r["next"] = a.next
        save(a.file, rows)
        print(f"{r['title']} at {r['company']}: noted. Next: {r['next'] or 'nothing'}")
    elif a.cmd == "counts":
        n = {s: 0 for s in STATUSES}
        for r in rows:
            n[r["status"]] = n.get(r["status"], 0) + 1
        print("  ".join(f"{s.upper()} {n[s]}" for s in STATUSES))


if __name__ == "__main__":
    main()
