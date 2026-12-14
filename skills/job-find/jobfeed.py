#!/usr/bin/env python3
"""Read open jobs straight from the job boards companies hire through.

Greenhouse, Lever, Ashby and SmartRecruiters publish every company's open jobs
as public data, the same list the company's own careers page shows. This reads
that list and nothing else. No sign-in, no account, and never Indeed, LinkedIn
or Glassdoor.

  python3 jobfeed.py fetch greenhouse:stripe lever:palantir --title marketing --out jobs.json
  python3 jobfeed.py companies companies.md --seen jobs.csv --out new.json
  python3 jobfeed.py detect "Notion"

Plain Python 3, nothing to install.
"""
import argparse
import csv
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

UA = "job-search-skill/1.0 (+https://github.com/pedrambuilds/job-search-skill)"
BOARDS = ("greenhouse", "lever", "ashby", "smartrecruiters")


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def plain(s):
    """HTML to readable text, keeping list items on their own lines."""
    if not s:
        return ""
    s = html.unescape(s)  # Greenhouse sends its HTML escaped once
    s = re.sub(r"(?i)<\s*(br|/p|/li|/h\d|/div|/ul)\s*/?>", "\n", s)
    s = re.sub(r"(?i)<\s*li[^>]*>", "\n- ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t ]+", " ", s)
    s = re.sub(r" *\n[ \n]*", "\n", s)
    return s.strip()


def day(v):
    """A date as YYYY-MM-DD, from ISO text or epoch milliseconds."""
    if v in (None, ""):
        return ""
    try:
        if isinstance(v, (int, float)):
            return datetime.fromtimestamp(v / 1000, timezone.utc).strftime("%Y-%m-%d")
        return datetime.fromisoformat(str(v).replace("Z", "+00:00")).strftime("%Y-%m-%d")
    except ValueError:
        return str(v)[:10]


MONEY = re.compile(
    r"\$\s?(\d{2,3}(?:,\d{3})+|\d{2,3}(?:\.\d+)?\s?[kK])(?![\d,])"
    r"(?:\s*(?:-|–|—|to)\s*\$?\s?(\d{2,3}(?:,\d{3})+|\d{2,3}(?:\.\d+)?\s?[kK])(?![\d,]))?"
)


def amount(s):
    s = s.replace(",", "").replace(" ", "").lower()
    return float(s[:-1]) * 1000 if s.endswith("k") else float(s)


def pay_range(text):
    """The first yearly US dollar range in a posting, as (low, high), else (None, None)."""
    for m in MONEY.finditer(text or ""):
        lo = amount(m.group(1))
        hi = amount(m.group(2)) if m.group(2) else lo
        if 15000 <= lo <= 2000000 and hi >= lo:
            return int(lo), int(hi)
    return None, None


def pretty(slug):
    return re.sub(r"[-_]+", " ", slug).strip().title()


def job(board, slug, company, jid, title, location, url, posted, text, remote=None, team="", pay=""):
    lo, hi = pay_range(pay + "\n" + text)
    location = location or ""
    if remote is None:
        remote = bool(re.search(r"\bremote\b", location + " " + title, re.I))
    return {
        "id": f"{board}:{slug}:{jid}", "company": company, "title": (title or "").strip(),
        "location": location, "remote": bool(remote), "team": team or "", "url": url or "",
        "posted": day(posted), "pay": pay or "", "pay_min": lo, "pay_max": hi,
        "board": board, "text": (text or "")[:9000],
    }


def wanted(title, words):
    return not words or any(w.lower() in (title or "").lower() for w in words)


# ---- one reader per board ----

def greenhouse(slug, name, words, cap):
    if not name:
        try:
            name = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}").get("name")
        except (urllib.error.URLError, ValueError):
            name = None
    d = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true&pay_transparency=true")
    for j in d.get("jobs", []):
        if not wanted(j.get("title"), words):
            continue
        pay = ""
        for r in j.get("pay_input_ranges") or []:  # filled in only by companies that publish their pay ranges
            if r.get("min_cents"):
                pay = f"${r['min_cents'] // 100:,} - ${(r.get('max_cents') or r['min_cents']) // 100:,} {r.get('currency_type', '')}".strip()
                break
        yield job("greenhouse", slug, j.get("company_name") or name or pretty(slug), j.get("id"), j.get("title"),
                  (j.get("location") or {}).get("name"), j.get("absolute_url"),
                  j.get("first_published") or j.get("updated_at"), plain(j.get("content")),
                  team=", ".join(x.get("name", "") for x in j.get("departments") or []), pay=pay)


def lever(slug, name, words, cap):
    for j in get(f"https://api.lever.co/v0/postings/{slug}?mode=json"):
        if not wanted(j.get("text"), words):
            continue
        cat = j.get("categories") or {}
        parts = [j.get("descriptionPlain") or plain(j.get("description"))]
        for item in j.get("lists") or []:
            parts.append((item.get("text") or "") + "\n" + plain(item.get("content")))
        parts.append(j.get("additionalPlain") or "")
        sr = j.get("salaryRange") or {}
        pay = ""
        if sr.get("min"):
            pay = f"${sr['min']:,} - ${sr.get('max', sr['min']):,} {sr.get('currency', '')} {sr.get('interval', '')}".strip()
        remote = True if j.get("workplaceType") == "remote" else None
        yield job("lever", slug, name or pretty(slug), j.get("id"), j.get("text"), cat.get("location"),
                  j.get("hostedUrl"), j.get("createdAt"), "\n".join(p for p in parts if p),
                  remote=remote, team=cat.get("team", ""), pay=pay)


def ashby(slug, name, words, cap):
    d = get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true")
    for j in d.get("jobs", []):
        if j.get("isListed") is False or not wanted(j.get("title"), words):
            continue
        comp = (j.get("compensation") or {}).get("compensationTierSummary") or ""
        remote = bool(j.get("isRemote")) or str(j.get("workplaceType", "")).lower() == "remote"
        yield job("ashby", slug, name or pretty(slug), j.get("id"), j.get("title"), j.get("location"),
                  j.get("jobUrl"), j.get("publishedAt"), j.get("descriptionPlain") or plain(j.get("descriptionHtml")),
                  remote=remote or None, team=j.get("department") or j.get("team") or "", pay=comp)


def smartrecruiters(slug, name, words, cap):
    base = f"https://api.smartrecruiters.com/v1/companies/{slug}/postings"
    rows, off = [], 0
    while len(rows) < cap:
        q = {"limit": 100, "offset": off}
        if words:
            q["q"] = words[0]
        d = get(base + "?" + urllib.parse.urlencode(q))
        got = d.get("content", [])
        rows += [j for j in got if wanted(j.get("name"), words)]
        off += len(got)
        if not got or off >= d.get("totalFound", 0) or off >= 1000:
            break

    def detail(j):
        try:
            dd = get(f"{base}/{j['id']}")
        except (urllib.error.URLError, ValueError):
            dd = {}
        sec = (dd.get("jobAd") or {}).get("sections") or {}
        text = "\n".join(plain((sec.get(k) or {}).get("text")) for k in
                         ("jobDescription", "qualifications", "additionalInformation", "companyDescription"))
        loc = j.get("location") or {}
        where = ", ".join(x for x in (loc.get("city"), loc.get("region"), (loc.get("country") or "").upper()) if x)
        return job("smartrecruiters", slug, name or (j.get("company") or {}).get("name") or pretty(slug), j.get("id"),
                   j.get("name"), where, dd.get("postingUrl") or f"https://jobs.smartrecruiters.com/{slug}/{j['id']}",
                   j.get("releasedDate"), text, remote=True if loc.get("remote") else None,
                   team=(j.get("department") or {}).get("label", ""))

    with ThreadPoolExecutor(8) as ex:
        yield from ex.map(detail, rows[:cap])


READ = {"greenhouse": greenhouse, "lever": lever, "ashby": ashby, "smartrecruiters": smartrecruiters}


def read_board(board, slug, name, words, cap):
    try:
        return list(READ[board](slug, name, words, cap)), None
    except urllib.error.HTTPError as e:
        return [], f"{board}:{slug}: no public board there ({e.code})"
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        return [], f"{board}:{slug}: could not read it ({e})"


# ---- companies.md ----

ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.+?)\s*$")
TAGGED = re.compile(r"\b(greenhouse|lever|ashby|smartrecruiters):([A-Za-z0-9_.\-]+)", re.I)


def read_companies(path):
    """Each list line is one company: '- Name  greenhouse:slug', or '- Name  https://its/careers/page'."""
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = ITEM.match(line)
            if not m:
                continue
            body = m.group(1)
            b = TAGGED.search(body)
            u = re.search(r"https?://[^\s)>]+", body)
            name = re.sub(r"https?://[^\s)>]+", "", TAGGED.sub("", body))
            name = re.split(r"\s+[|—–]\s*|\s+-\s+|\s*\(", name)[0].strip(" *`:<>")
            if name:
                out.append((name, b.group(1).lower() if b else None, b.group(2) if b else None, u.group(0) if u else ""))
    return out


def seen_in(path):
    """Ids and links already in the tracker, so a run only reports what's new."""
    ids = set()
    if path and os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ids.update(x for x in (r.get("id"), r.get("url")) if x)
    return ids


# ---- detect: which board is a company on? ----

def slugs(name):
    w = re.findall(r"[a-z0-9]+", name.lower().replace("&", " and "))
    w2 = [x for x in w if x not in ("and", "inc", "llc", "ltd", "co", "the", "company", "corp")]
    out = []
    for s in ("".join(w2), "-".join(w2), "".join(w), "-".join(w), w2[0] if w2 else ""):
        if s and s not in out:
            out.append(s)
    return out


def probe(board, slug):
    try:
        if board == "greenhouse":
            d = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs", timeout=15)
            j = d.get("jobs", [])
            return len(j), (j[0].get("absolute_url") if j else "")
        if board == "lever":
            j = get(f"https://api.lever.co/v0/postings/{slug}?mode=json", timeout=20)
            return len(j), (j[0].get("hostedUrl") if j else "")
        if board == "ashby":
            j = get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", timeout=25).get("jobs", [])
            return len(j), (j[0].get("jobUrl") if j else "")
        if board == "smartrecruiters":
            d = get(f"https://api.smartrecruiters.com/v1/companies/{slug}/postings?limit=1", timeout=15)
            c = d.get("content", [])
            return d.get("totalFound", 0), (f"https://jobs.smartrecruiters.com/{slug}/{c[0]['id']}" if c else "")
    except (urllib.error.URLError, TimeoutError, ValueError):
        return None, ""
    return None, ""


def detect(name):
    tries = [(b, s) for s in slugs(name) for b in BOARDS]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda t: (t, probe(*t)), tries))
    return [(b, s, n, url) for (b, s), (n, url) in res if n]


# ---- output ----

def keep(jobs, days, where):
    out = []
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d") if days else ""
    places = [w.lower() for w in where or []]
    for j in jobs:
        if since and j["posted"] and j["posted"] < since:
            continue
        if places and not any((p == "remote" and j["remote"]) or p in j["location"].lower() for p in places):
            continue
        out.append(j)
    return out


def summary(jobs, errors):
    for e in errors:
        print("  !", e)
    by = {}
    for j in jobs:
        by[j["company"]] = by.get(j["company"], 0) + 1
    print(f"{len(jobs)} open jobs from {len(by)} companies" + (": " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())) if by else ""))
    for j in sorted(jobs, key=lambda x: x["posted"], reverse=True)[:25]:
        where = j["location"] + (" (remote)" if j["remote"] and "remote" not in j["location"].lower() else "")
        print(f"  {j['posted'] or '          '}  {j['company']}: {j['title']}  [{where}]  {j['url']}")
    if len(jobs) > 25:
        print(f"  ... and {len(jobs) - 25} more (all of them are in the --out file)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for cmd in ("fetch", "companies"):
        p = sub.add_parser(cmd)
        p.add_argument("what", nargs="+", help="board:slug ..." if cmd == "fetch" else "companies.md")
        p.add_argument("--title", default="", help="keep titles with any of these words, comma separated")
        p.add_argument("--where", default="", help="keep these places, comma separated; 'remote' keeps remote jobs")
        p.add_argument("--days", type=int, default=0, help="only jobs posted in the last N days")
        p.add_argument("--seen", default="", help="jobs.csv: leave out jobs already in it")
        p.add_argument("--cap", type=int, default=60, help="most jobs to read in full per SmartRecruiters company")
        p.add_argument("--out", default="", help="write every job, with its full text, to this JSON file")
    d = sub.add_parser("detect")
    d.add_argument("name", nargs="+")
    a = ap.parse_args()

    if a.cmd == "detect":
        name = " ".join(a.name)
        hits = detect(name)
        if not hits:
            print(f"No public board found for {name}. Check its careers page in Chrome instead.")
        for b, s, n, url in hits:
            print(f"{b}:{s}  {n} open jobs  e.g. {url}")
        if hits:
            print("Check one link is really this company before you save it to companies.md.")
        return

    words = [w.strip() for w in a.title.split(",") if w.strip()]
    if a.cmd == "fetch":
        todo = []
        for t in a.what:
            b, _, s = t.partition(":")
            if b.lower() not in READ or not s:
                sys.exit(f"'{t}' should look like greenhouse:stripe ({', '.join(BOARDS)})")
            todo.append((None, b.lower(), s))
    else:
        todo = read_companies(a.what[0])
        for name, b, s, url in todo:
            if not b:
                print(f"  - {name}: no public board saved; check {url or 'its careers page'} in Chrome")
        todo = [t[:3] for t in todo if t[1]]

    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda t: read_board(t[1], t[2], t[0], words, a.cap), todo))
    jobs, errors = [], []
    for got, err in res:
        jobs += got
        if err:
            errors.append(err)
    seen = seen_in(a.seen)
    jobs = [j for j in keep(jobs, a.days, [w.strip() for w in a.where.split(",") if w.strip()])
            if j["id"] not in seen and j["url"] not in seen]
    summary(jobs, errors)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(jobs, f, indent=1, ensure_ascii=False)
        print(f"wrote {len(jobs)} jobs to {a.out}")


if __name__ == "__main__":
    main()
