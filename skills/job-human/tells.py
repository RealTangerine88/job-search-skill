#!/usr/bin/env python3
"""Find the words that make a cover letter or email sound machine-written.

  python3 tells.py letter.md
  python3 tells.py letter.md --strict      also flags the softer ones

Each hit comes with a plainer way to say it. Fix them in your own voice:
say what you did, with the real number, in the words you'd use out loud.
Plain Python 3, nothing to install.
"""
import re
import sys

# (phrase, what to do instead). Matched as whole words, any case.
TELLS = [
    ("i am writing to express my interest", "start with why this company: one real thing you know about it"),
    ("i am excited to apply", "skip it and say what you'd do there"),
    ("i am thrilled", "cut it"),
    ("i believe i would be a great fit", "show the fit with one result instead"),
    ("i am confident that", "cut it and say the thing"),
    ("proven track record", "give the one result that proves it"),
    ("results-driven", "name the result"),
    ("detail-oriented", "give an example, or cut it"),
    ("team player", "say who you worked with and what you made together"),
    ("fast-paced environment", "cut it"),
    ("passionate about", "say what you did about it"),
    ("leverage", "use"),
    ("utilize", "use"),
    ("spearheaded", "led"),
    ("delve", "look at"),
    ("synergy", "cut it"),
    ("dynamic", "cut it"),
    ("esteemed", "cut it"),
    ("align with", "fit, or match"),
    ("unique blend", "cut it"),
    ("eager to contribute", "say what you'd do first"),
    ("hit the ground running", "say what you'd do in the first month"),
    ("cutting-edge", "new, or name the thing"),
    ("seamless", "smooth, or cut it"),
    ("robust", "strong, or cut it"),
    ("game-changer", "cut it"),
    ("testament to", "shows"),
    ("in today's", "cut the scene-setting"),
    ("ever-evolving", "cut it"),
    ("landscape", "market, or field"),
    ("tapestry", "cut it"),
    ("furthermore", "also"),
    ("moreover", "also"),
    ("additionally", "also"),
    ("thank you for your time and consideration", "Thanks for reading."),
]
SOFT = [
    ("excited", "use once at most"),
    ("opportunity", "say the job's name"),
    ("innovative", "say what's new about it"),
    ("impactful", "give the number"),
    ("strategic", "say the plan"),
]


def pattern(phrase):
    """A phrase as a whole-word pattern; a single word also matches its -s, -ed and -ing forms."""
    if " " in phrase or "-" in phrase:
        return r"(?<![a-z])" + re.escape(phrase) + r"(?![a-z])"
    base = phrase[:-1] if phrase.endswith("e") else phrase
    return r"(?<![a-z])" + re.escape(base) + r"(?:e|es|ed|ing|s|d)?(?![a-z])"


def scan(text, strict=False):
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        for phrase, fix in TELLS + (SOFT if strict else []):
            if re.search(pattern(phrase), low):
                hits.append((n, phrase, fix))
        if line.count("—") >= 2:
            hits.append((n, "— — (two long dashes in a line)", "use a full stop or a comma"))
        if re.search(r"\bnot (just|only)\b.{1,60}\bbut (also )?\b", low):
            hits.append((n, "not just X but Y", "say Y"))
    return hits


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    with open(args[0], encoding="utf-8", errors="ignore") as f:
        text = f.read()
    hits = scan(text, "--strict" in sys.argv)
    for n, phrase, fix in hits:
        print(f"line {n:>3}: \"{phrase}\"  ->  {fix}")
    words = len(re.findall(r"\b\w+\b", text))
    print(f"{len(hits)} to fix in {words} words." if hits else f"Reads like a person. {words} words.")


if __name__ == "__main__":
    main()
