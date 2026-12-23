"""Offline smoke tests for the other Python scripts."""
import json
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

from helpers import FIXTURES, PYTHON, ROOT, load

fit = load("skills/job-resume/fit.py", "fit")
makedoc = load("skills/job-resume/makedoc.py", "makedoc")
jobfeed = load("skills/job-find/jobfeed.py", "jobfeed")
tells = load("skills/job-human/tells.py", "tells")
match = load("skills/job-find/match.py", "match")
redflags = load("skills/job-check/redflags.py", "redflags")

RESUME = ROOT / "skills" / "job-profile" / "example-resume.md"
PROFILE = ROOT / "skills" / "job-profile" / "profile-template.md"
COMPANIES = ROOT / "skills" / "job-morning" / "companies-template.md"


def run(script, *args):
    return subprocess.run(
        [PYTHON, str(ROOT / script), *args],
        capture_output=True, text=True, check=False,
    )


class FitSmokeTests(unittest.TestCase):
    def test_example_resume_matches_email_posting(self):
        r = run("skills/job-resume/fit.py", str(RESUME), str(FIXTURES / "posting.txt"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Match:", r.stdout)
        self.assertIn("email marketing", r.stdout.lower())
        self.assertIn("product launches", r.stdout.lower())
        self.assertRegex(r.stdout, r"Match: [1-9]\d?%")

    def test_reads_example_resume(self):
        text = fit.read(str(RESUME))
        self.assertIn("Jordan Ellis", text)
        self.assertIn("HubSpot", text)


class MakeDocSmokeTests(unittest.TestCase):
    def test_example_resume_becomes_docx(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "resume.docx"
            r = run("skills/job-resume/makedoc.py", str(RESUME), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(out.exists())
            with zipfile.ZipFile(out) as z:
                names = set(z.namelist())
                xml = z.read("word/document.xml").decode("utf-8")
            self.assertIn("word/document.xml", names)
            self.assertIn("Jordan Ellis", xml)
            self.assertNotIn("made-up", xml.lower())

    def test_bold_markdown_becomes_word_run(self):
        xml = makedoc.runs("Hello **world**")
        self.assertIn("<w:b/>", xml)
        self.assertIn("world", xml)


class JobfeedSmokeTests(unittest.TestCase):
    def test_help_exits_cleanly_without_network(self):
        r = run("skills/job-find/jobfeed.py", "--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("greenhouse", r.stdout.lower())

    def test_offline_helpers_and_companies_template(self):
        self.assertEqual(jobfeed.plain("<p>Hello</p><ul><li>One</li></ul>"), "Hello\n- One")
        self.assertEqual(jobfeed.day("2026-12-20T12:00:00Z"), "2026-12-20")
        self.assertEqual(jobfeed.pay_range("Pay is $70,000 - $90,000 a year"), (70000, 90000))
        self.assertTrue(jobfeed.wanted("Email Marketing Manager", ["marketing"]))
        self.assertFalse(jobfeed.wanted("Engineer", ["marketing"]))
        companies = jobfeed.read_companies(str(COMPANIES))
        names = [c[0] for c in companies]
        self.assertEqual(names, [
            "Brightline Foods", "Harbor & Pine", "Juniper Travel", "Atlas Bikes", "Sunday Coffee",
        ])
        self.assertEqual(companies[0][1:], ("greenhouse", "brightlinefoods", ""))
        self.assertEqual(companies[-1][1:], (None, None, "https://sundaycoffee.example/careers"))
        kept = jobfeed.keep([
            {"title": "A", "posted": "2026-12-20", "remote": True, "location": "Remote"},
            {"title": "B", "posted": "2020-01-01", "remote": False, "location": "NYC"},
        ], 0, ["remote"])
        self.assertEqual([j["title"] for j in kept], ["A"])


class TellsSmokeTests(unittest.TestCase):
    def test_flags_machine_phrases_and_clears_plain_text(self):
        hits = tells.scan((FIXTURES / "letter-tells.md").read_text(encoding="utf-8"))
        phrases = [h[1] for h in hits]
        self.assertIn("i am excited to apply", phrases)
        self.assertIn("leverage", phrases)
        self.assertEqual(tells.scan((FIXTURES / "letter-clean.md").read_text(encoding="utf-8")), [])

    def test_cli_reports_hits(self):
        r = run("skills/job-human/tells.py", str(FIXTURES / "letter-tells.md"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("i am excited to apply", r.stdout)
        clean = run("skills/job-human/tells.py", str(FIXTURES / "letter-clean.md"))
        self.assertEqual(clean.returncode, 0, clean.stderr)
        self.assertIn("Reads like a person", clean.stdout)


class MatchAndCheckSmokeTests(unittest.TestCase):
    def test_profile_template_scores_fixture_jobs(self):
        profile = match.read_profile(str(PROFILE))
        self.assertIn("Marketing Manager", profile["titles"])
        self.assertIn("door to door", profile["avoid"])
        jobs = json.loads((FIXTURES / "jobs.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "matches.csv"
            r = run(
                "skills/job-find/match.py", str(PROFILE), str(FIXTURES / "jobs.json"),
                "--top", "10", "--csv", str(csv_path),
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Email Marketing Manager at Lumen Foods", r.stdout)
            self.assertIn("deal-breaker: commission only, door to door", r.stdout)
            self.assertTrue(csv_path.exists())
            self.assertEqual(len(jobs), 3)

    def test_redflags_cli_on_fixture_jobs(self):
        r = run("skills/job-check/redflags.py", str(FIXTURES / "jobs.json"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("No red flags", r.stdout)
        self.assertEqual(redflags.check("Build gift card checkout for merchants."), [])


if __name__ == "__main__":
    unittest.main()
