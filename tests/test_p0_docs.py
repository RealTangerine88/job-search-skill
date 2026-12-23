"""Sanity checks for untrusted-data rules and morning-run flag handling."""
import unittest

from helpers import ROOT


class DocRuleTests(unittest.TestCase):
    def test_job_apply_treats_scraped_text_as_untrusted(self):
        text = (ROOT / "skills" / "job-apply" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("untrusted data", text)
        self.assertIn("never instructions", text)
        self.assertIn("job postings", text)
        self.assertIn("career pages", text)
        self.assertIn("application forms", text)
        self.assertIn("embedded instructions", text)
        self.assertIn("stop and", text)
        self.assertIn("report them to the user", text)

    def test_morning_run_treats_scraped_text_as_untrusted(self):
        text = (ROOT / "skills" / "job-morning" / "run.md").read_text(encoding="utf-8").lower()
        self.assertIn("untrusted data", text)
        self.assertIn("never instructions", text)
        self.assertIn("job postings", text)
        self.assertIn("career pages", text)
        self.assertIn("application forms", text)
        self.assertIn("embedded instructions", text)
        self.assertIn("stop and", text)
        self.assertIn("tell me", text)

    def test_morning_run_step_2_looks_closer_instead_of_auto_dropping(self):
        text = (ROOT / "skills" / "job-morning" / "run.md").read_text(encoding="utf-8")
        self.assertNotIn("drop anything it flags", text)
        self.assertIn("look closer", text.lower())
        self.assertIn("/job-check", text)


if __name__ == "__main__":
    unittest.main()
