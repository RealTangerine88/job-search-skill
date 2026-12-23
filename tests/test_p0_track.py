"""Regression tests for track.py add(): within-batch dedupe and empty id/url."""
import csv
import subprocess
import tempfile
import unittest
from pathlib import Path

from helpers import PYTHON, ROOT

TRACK = ROOT / "skills" / "job-track" / "track.py"
COLS = ["id", "company", "title", "location", "url", "score", "why"]


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)


def run_track(jobs, *args):
    return subprocess.run(
        [PYTHON, str(TRACK), "--file", str(jobs), *args],
        capture_output=True, text=True, check=False,
    )


def read_titles(jobs):
    with open(jobs, newline="", encoding="utf-8") as f:
        return [r["title"] for r in csv.DictReader(f)]


class TrackAddTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.jobs = self.dir / "jobs.csv"

    def tearDown(self):
        self.tmp.cleanup()

    def test_within_batch_duplicate_id_and_url_are_skipped(self):
        src = self.dir / "in.csv"
        write_csv(src, [
            {"id": "abc", "company": "A", "title": "T1", "location": "X", "url": "http://a", "score": "80", "why": ""},
            {"id": "abc", "company": "A", "title": "T1dup", "location": "X", "url": "http://a2", "score": "80", "why": ""},
            {"id": "xyz", "company": "B", "title": "T2", "location": "X", "url": "http://b", "score": "70", "why": ""},
            {"id": "xyz2", "company": "B", "title": "T2dup", "location": "X", "url": "http://b", "score": "70", "why": ""},
        ])
        r = run_track(self.jobs, "add", str(src))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("added 2 "), r.stdout)
        self.assertEqual(read_titles(self.jobs), ["T1", "T2"])

        found = run_track(self.jobs, "set", "abc", "ready")
        self.assertEqual(found.returncode, 0, found.stderr)
        self.assertIn("ready", found.stdout)

        counts = run_track(self.jobs, "counts")
        self.assertIn("FOUND 1", counts.stdout)
        self.assertIn("READY 1", counts.stdout)

    def test_empty_id_or_url_are_not_treated_as_duplicates(self):
        src = self.dir / "in.csv"
        write_csv(src, [
            {"id": "", "company": "C", "title": "NoId1", "location": "X", "url": "http://c1", "score": "60", "why": ""},
            {"id": "", "company": "D", "title": "NoId2", "location": "X", "url": "http://c2", "score": "60", "why": ""},
            {"id": "e1", "company": "E", "title": "NoUrl1", "location": "X", "url": "", "score": "50", "why": ""},
            {"id": "e2", "company": "F", "title": "NoUrl2", "location": "X", "url": "", "score": "50", "why": ""},
            {"id": "", "company": "Z", "title": "BothEmpty1", "location": "X", "url": "", "score": "40", "why": ""},
            {"id": "", "company": "Y", "title": "BothEmpty2", "location": "X", "url": "", "score": "40", "why": ""},
        ])
        r = run_track(self.jobs, "add", str(src))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("added 6 "), r.stdout)
        self.assertEqual(
            read_titles(self.jobs),
            ["NoId1", "NoId2", "NoUrl1", "NoUrl2", "BothEmpty1", "BothEmpty2"],
        )

        later = self.dir / "later.csv"
        write_csv(later, [
            {"id": "", "company": "G", "title": "LaterEmptyId", "location": "X", "url": "http://g", "score": "60", "why": ""},
            {"id": "h1", "company": "H", "title": "LaterEmptyUrl", "location": "X", "url": "", "score": "60", "why": ""},
            {"id": "e1", "company": "E", "title": "NoUrl1again", "location": "X", "url": "", "score": "50", "why": ""},
        ])
        r = run_track(self.jobs, "add", str(later))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("added 2 "), r.stdout)
        titles = read_titles(self.jobs)
        self.assertIn("LaterEmptyId", titles)
        self.assertIn("LaterEmptyUrl", titles)
        self.assertNotIn("NoUrl1again", titles)


if __name__ == "__main__":
    unittest.main()
