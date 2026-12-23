#!/usr/bin/env python3
"""Score job postings against your profile, 0 to 100, and keep the best ones.

  python3 match.py profile.md jobs.json --top 50 --csv matches.csv

profile.md is the one /job-profile writes (titles, where, pay_floor, skills,
deal_breakers, level). jobs.json comes from jobfeed.py. Every score comes with
its reasons, so you can see why a job is on the list.

What counts, out of 100: the title (35), your skills named in the posting (35),
the place or remote (15), the pay against your floor (10), how new it is (5).
A deal-breaker in the posting drops a job to 20 or less.

Plain Python 3, nothing to install.
"""
import argparse
import csv
import json
import re
import sys
from datetime import datetime, timezone

STOP = set("""a an and are as at be by for from has have in into is it its of on or our that the their this to we
will with you your they them who what when where how all any can may more most other some such than then
there these those via per new""".split())
SENIOR = {"senior", "sr", "staff", "principal", "lead", "director", "head", "vp", "vice", "chief"}
TOP = {"director", "head", "vp", "vice", "chief", "principal", "staff"}
JUNIOR = {"intern", "internship", "junior", "jr", "entry", "graduate", "apprentice", "trainee"}


def stem(w):
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def words(s):
    return {stem(w) for w in re.findall(r"[a-z0-9+#]+", (s or "").lower()) if w not in STOP}


def money(v):
    if not v:
        return None
    m = re.search(r"(\d[\d,.]*)\s*([kK])?", str(v))
    if not m:
        return None
    n = float(m.group(1).replace(",", ""))
    return int(n * 1000) if m.group(2) else int(n)


def read_profile(path):
    raw = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^\s*[-*]?\s*\**([A-Za-z _]+?)\**\s*:\s*(.+?)\s*$", line)
            if m:
                raw[m.group(1).strip().lower().replace(" ", "_")] = m.group(2)
    split = lambda k: [x.strip() for x in re.split(r"[,;]", raw.get(k, "")) if x.strip()]
    p = {"titles": split("titles"), "where": split("where"), "skills": split("skills"),
         "avoid": split("deal_breakers"), "floor": money(raw.get("pay_floor")), "level": raw.get("level", "").lower().strip()}
    if not p["titles"]:
        sys.exit(f"{path} has no 'titles:' line. Run /job-profile first.")
    return p


def title_fit(title, wants):
    low, t = title.lower(), words(title)
    best = 0.0
    for w in wants:
        if w.lower() in low:
            return 1.0
        ww = words(w)
        if ww:  # all the words but not together ("Engineering Manager, Marketing") counts for less
            share = len(ww & t) / len(ww)
            best = max(best, 0.8 if share == 1 else 0.7 * share)
    return best


def has(text_low, text_words, phrase):
    ph = phrase.lower()
    if re.search(r"(?<![a-z0-9])" + re.escape(ph) + r"(?![a-z0-9])", text_low):
        return True
    ws = words(ph)
    return bool(ws) and ws <= text_words


def has_breaker(text_low, text_words, phrase):
    toks = re.findall(r"[a-z0-9+#]+", (phrase or "").lower())
    if len(toks) <= 1:
        return has(text_low, text_words, phrase)
    ph = phrase.lower()
    if re.search(r"(?<![a-z0-9])" + re.escape(ph) + r"(?![a-z0-9])", text_low):
        return True
    text_toks = re.findall(r"[a-z0-9+#]+", text_low)
    n = len(toks)
    return any(text_toks[i:i + n] == toks for i in range(len(text_toks) - n + 1))


def level_gap(title, level):
    t = set(re.findall(r"[a-z]+", title.lower()))
    if level in ("intern", "junior", "entry", "entry level", "graduate"):
        return "more senior than you're aiming" if t & SENIOR else ""
    if level in ("senior", "lead", "manager", "director", "executive"):
        return "a junior role" if t & JUNIOR else ""
    if t & JUNIOR:
        return "a junior role"
    if t & TOP:
        return "more senior than you're aiming"
    return ""


def score(job, p, today):
    why, total = [], 0
    text = job.get("title", "") + "\n" + job.get("text", "")
    low, tw = text.lower(), words(text)

    tf = title_fit(job.get("title", ""), p["titles"])
    total += round(35 * tf)
    why.append("title fits" if tf >= 1 else f"title {int(tf * 100)}% like yours" if tf else "different title")

    if p["skills"]:
        hit = [s for s in p["skills"] if has(low, tw, s)]
        total += round(35 * min(1.0, len(hit) / max(1.0, 0.6 * len(p["skills"]))))
        why.append(f"{len(hit)} of your {len(p['skills'])} skills" + (f" ({', '.join(hit[:4])})" if hit else ""))
    else:
        total += 15

    places = [w.lower() for w in p["where"]]
    loc = (job.get("location") or "").lower()
    if not places:
        total += 15
    elif any((w == "remote" and job.get("remote")) or (w != "remote" and w in loc) for w in places):
        total += 15
        why.append("remote" if job.get("remote") and "remote" in places else "in your area")
    else:
        why.append(f"in {job.get('location') or 'an unlisted place'}")

    hi = job.get("pay_max")
    if p["floor"] and hi:
        if hi >= p["floor"]:
            total += 10
            why.append(f"pays up to ${hi:,}")
        else:
            why.append(f"pays under your floor (${hi:,})")
    else:
        total += 5

    posted = job.get("posted") or ""
    if posted:
        try:
            age = (today - datetime.strptime(posted, "%Y-%m-%d").replace(tzinfo=timezone.utc)).days
            total += 5 if age <= 14 else 3 if age <= 30 else 0
            why.append(f"posted {age} days ago" if age > 0 else "posted today")
        except ValueError:
            total += 2
    else:
        total += 2

    gap = level_gap(job.get("title", ""), p["level"])
    if gap:
        total -= 15
        why.append(gap)
    bad = [d for d in p["avoid"] if has_breaker(low, tw, d)]
    if bad:
        total = min(total, 20)
        why.append("deal-breaker: " + ", ".join(bad))
    return max(0, min(100, total)), why


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profile")
    ap.add_argument("jobs", help="jobs.json from jobfeed.py")
    ap.add_argument("--top", type=int, default=50, help="how many to keep (default 50)")
    ap.add_argument("--min", type=int, default=0, help="leave out anything scoring under this")
    ap.add_argument("--csv", default="", help="write the kept jobs here, ready for track.py add")
    ap.add_argument("--out", default="", help="write the kept jobs, with full text, to this JSON file")
    a = ap.parse_args()

    p = read_profile(a.profile)
    with open(a.jobs, encoding="utf-8") as f:
        jobs = json.load(f)
    today = datetime.now(timezone.utc)
    ranked = []
    for j in jobs:
        s, why = score(j, p, today)
        if s >= a.min:
            ranked.append({**j, "score": s, "why": "; ".join(why)})
    ranked.sort(key=lambda j: (-j["score"], j.get("posted") or ""), reverse=False)
    ranked = ranked[:a.top]

    print(f"{len(ranked)} best of {len(jobs)} jobs for {', '.join(p['titles'])}")
    for i, j in enumerate(ranked, 1):
        print(f"{i:>3}. {j['score']:>3}  {j['title']} at {j['company']} [{j.get('location', '')}]")
        print(f"          {j['why']}")
        print(f"          {j.get('url', '')}")
    if a.csv:
        cols = ["id", "company", "title", "location", "url", "score", "posted", "pay", "why"]
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for j in ranked:
                w.writerow({**j, "pay": j.get("pay") or (f"${j['pay_min']:,} - ${j['pay_max']:,}" if j.get("pay_min") else "")})
        print(f"wrote {len(ranked)} to {a.csv}")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(ranked, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
