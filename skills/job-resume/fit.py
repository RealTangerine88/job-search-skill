#!/usr/bin/env python3
"""How much of what a job posting asks for is already in your resume.

  python3 fit.py resume.md posting.txt
  python3 fit.py resume.docx jobs.json --pick 3        (the 3rd job in a jobfeed.py file)
  python3 fit.py resume.md jobs.json --pick greenhouse:stripe:8257502

It pulls the things the posting asks for (the words and two-word phrases it
leans on, most of all in its bullet points), then checks which of them your
resume already says. Run it before and after a rewrite: the number should go
up only because your real experience is now said in the posting's words.

Reads .md, .txt and .docx. For a PDF, save it as text first.
Plain Python 3, nothing to install.
"""
import argparse
import json
import re
import sys
import zipfile
from collections import Counter

STOP = set("""a about above across after again all also am an and any are as at be because been before being both but
by can could did do does doing down during each either else etc even ever every few for from further get gets got
had has have having he her here hers him his how i if in into is it its itself just let like make makes many may me
might more most much must my need needs no nor not now of off on once one only or other our ours out over own per
please plus same she should so some such than that the their them then there these they this those through to too
under until up upon us use used using very via was we well were what when where whether which while who whom why
will with within without would yes yet you your yours""".split())
# Words every posting uses that say nothing about the job itself.
FLUFF = set("""ability able applicant applicants apply benefit benefits best candidate candidates company culture day
days employee employees employer environment equal excellent experience experienced great help ideal including
individual job join know knowledge level looking opportunity opportunities passion passionate people plus position
preferred qualification qualifications required requirement requirements responsibilities responsibility role
salary skill skills strong success successful team teams time understanding want way work working world year years
youll we're you'll you're it's what's who's within across ensure etc clear deep high highly impact impactful
drive driving own owning closely close key multiple various across things thing every across fast best-in-class
brief business-critical world-class end-to-end hands-on day-to-day""".split())


def stem(w):
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
        return w[:-1]
    return w


def tokens(s):
    return [w for w in re.findall(r"[a-z][a-z0-9+#.\-]*[a-z0-9+#]|[a-z]", s.lower())]


def read(path):
    if path.lower().endswith(".docx"):
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
        xml = re.sub(r"</w:p>", "\n", xml)
        return re.sub(r"<[^>]+>", "", xml)
    if path.lower().endswith(".pdf"):
        sys.exit("Save the PDF as text first (or let Claude read it and save resume.md), then run this on that.")
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def posting(path, pick):
    if not path.lower().endswith(".json"):
        return read(path), path
    with open(path, encoding="utf-8") as f:
        jobs = json.load(f)
    if not pick:
        sys.exit("That's a list of jobs: say which one with --pick (its number or its id).")
    if pick.isdigit():
        j = jobs[int(pick) - 1]
    else:
        j = next((x for x in jobs if x.get("id") == pick), None)
        if not j:
            sys.exit(f"No job with id {pick} in {path}.")
    return j.get("title", "") + "\n" + j.get("text", ""), f"{j.get('title')} at {j.get('company')}"


def asks(text, company_words, n=20):
    """What the posting asks for: its weightiest words and phrases, more weight in bullet points."""
    weight, shown = Counter(), {}
    text = re.sub(r"https?://\S+|www\.\S+|\S+@\S+", " ", text)  # links and emails are not asks
    for line in text.splitlines():
        bullet = bool(re.match(r"^\s*([-*•·]|\d+[.)])\s+", line))
        toks = tokens(line)
        keep = [t for t in toks if t not in STOP and t not in FLUFF and t not in company_words and not t.isdigit() and len(t) > 2]
        for t in keep:
            k = stem(t)
            weight[k] += 2 if bullet else 1
            shown.setdefault(k, t)
        for a, b in zip(toks, toks[1:]):
            if a in STOP or b in STOP or a in FLUFF or b in FLUFF or a in company_words or b in company_words or len(a) < 3 or len(b) < 3:
                continue
            k = stem(a) + " " + stem(b)
            weight[k] += 3 if bullet else 1.5
            shown.setdefault(k, a + " " + b)
    picked = []
    for k, w in weight.most_common():
        if len(picked) >= n:
            break
        if " " not in k and w < 2:
            continue
        if " " in k and w < 3:
            continue
        # a phrase already covers its own words
        if any(k in p.split(" ") or (" " in k and k == p) for p in picked):
            continue
        picked.append(k)
    return [(k, weight[k], shown[k]) for k in picked]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("resume")
    ap.add_argument("posting", help="the posting as text, or a jobfeed.py JSON file with --pick")
    ap.add_argument("--pick", default="", help="which job in a JSON file: its number (from 1) or its id")
    ap.add_argument("--n", type=int, default=20, help="how many asks to check (default 20)")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    a = ap.parse_args()

    text, label = posting(a.posting, a.pick)
    company = set()
    m = re.search(r" at (.+)$", label)
    if m:
        company = {w for w in tokens(m.group(1))}
    have = " ".join(stem(t) for t in tokens(read(a.resume)))
    have_set = set(have.split())
    found, missing, got, total = [], [], 0.0, 0.0
    for k, w, shown in asks(text, company, a.n):
        ok = (k in have) if " " in k else (k in have_set)
        total += w
        if ok:
            got += w
            found.append(shown)
        else:
            missing.append(shown)
    pct = round(100 * got / total) if total else 0
    if a.json:
        print(json.dumps({"job": label, "match": pct, "in_resume": found, "missing": missing}, indent=1))
        return
    print(f"{label}")
    print(f"Match: {pct}%  ({len(found)} of {len(found) + len(missing)} things this posting asks for)")
    print("In your resume:  " + (", ".join(found) or "nothing yet"))
    print("Not in it yet:   " + (", ".join(missing) or "nothing"))
    print("Add one only where it's true of your work. If it isn't, leave it out.")


if __name__ == "__main__":
    main()
