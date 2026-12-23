"""Regression tests for multi-word deal-breakers vs bag-of-words skill matching."""
import unittest
from datetime import datetime, timezone

from helpers import load

match = load("skills/job-find/match.py", "match")


def breaker(text, phrase):
    return match.has_breaker(text.lower(), match.words(text), phrase)


class DealBreakerMatchTests(unittest.TestCase):
    def test_single_word_deal_breakers_still_match(self):
        self.assertTrue(breaker("This role is unpaid.", "unpaid"))
        self.assertFalse(breaker("This role is paid.", "unpaid"))
        self.assertTrue(breaker("Night shift warehouse.", "nights"))

    def test_multi_word_requires_phrase_or_tight_proximity(self):
        self.assertTrue(breaker("Sales role: door to door canvassing required.", "door to door"))
        self.assertTrue(breaker("Sales role: door-to-door canvassing required.", "door to door"))
        self.assertTrue(breaker("Sales role: door to door canvassing required.", "door-to-door"))
        self.assertTrue(breaker("This is a commission only sales position.", "commission only"))
        self.assertTrue(breaker("This is a commission-only sales position.", "commission only"))
        self.assertTrue(breaker("100% commission only, uncapped.", "commission only"))
        self.assertTrue(breaker("This is a commission-only sales position.", "commission-only"))

    def test_bag_of_words_no_longer_triggers_deal_breakers(self):
        self.assertFalse(breaker("You will open the front door for visitors.", "door to door"))
        self.assertFalse(breaker("Outdoor events coordinator. Door prizes and booth setup.", "door to door"))
        self.assertFalse(breaker("Base salary plus commission. Remote only.", "commission only"))
        self.assertFalse(breaker("Commission structure. Only senior candidates.", "commission only"))

    def test_skills_still_use_bag_of_words(self):
        text = "We need someone for marketing of email campaigns."
        self.assertTrue(match.has(text.lower(), match.words(text), "email marketing"))

    def test_score_caps_true_deal_breakers_only(self):
        profile = {
            "titles": ["Marketing Manager"],
            "where": ["Remote"],
            "skills": ["email marketing"],
            "avoid": ["commission only", "unpaid", "door to door"],
            "floor": 70000,
            "level": "mid",
        }
        today = datetime.now(timezone.utc)
        base = {
            "title": "Marketing Manager",
            "location": "Remote",
            "remote": True,
            "pay_max": 90000,
            "posted": today.date().isoformat(),
        }

        clean = {**base, "text": "You will greet visitors at the front door. Email marketing and newsletters."}
        score, why = match.score(clean, profile, today)
        self.assertGreater(score, 20)
        self.assertFalse(any("deal-breaker" in w for w in why), why)

        split = {**base, "text": "Email marketing. Base plus commission. Remote only."}
        score, why = match.score(split, profile, today)
        self.assertGreater(score, 20)
        self.assertFalse(any("deal-breaker" in w for w in why), why)

        doors = {**base, "text": "Email marketing. Door-to-door sales of newsletters."}
        score, why = match.score(doors, profile, today)
        self.assertLessEqual(score, 20)
        self.assertTrue(any("deal-breaker: door to door" in w for w in why), why)

        commission = {**base, "text": "Email marketing. 100% commission only."}
        score, why = match.score(commission, profile, today)
        self.assertLessEqual(score, 20)
        self.assertTrue(any("deal-breaker: commission only" in w for w in why), why)


if __name__ == "__main__":
    unittest.main()
