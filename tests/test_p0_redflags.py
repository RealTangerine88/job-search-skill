"""Regression tests for gift-card scam phrasing vs legitimate mentions."""
import unittest

from helpers import load

rf = load("skills/job-check/redflags.py", "redflags")


def gift_flagged(text):
    return any("gift card" in why for why in rf.check(text))


class GiftCardFlagTests(unittest.TestCase):
    def test_payments_product_mentions_are_not_flagged(self):
        clean = [
            "Payments engineer building gift card checkout and stored-value products.",
            "You will manage our gift card program and merchant settlements.",
            "Experience with gift cards, prepaid products, and issuer processing.",
            "Design APIs for digital gift cards and loyalty balances.",
        ]
        for text in clean:
            with self.subTest(text=text):
                self.assertFalse(gift_flagged(text), rf.check(text))

    def test_scam_phrasing_is_flagged(self):
        scams = [
            "Please buy gift cards and send us the codes.",
            "Purchase gift cards as payment for the starter kit.",
            "Candidates must purchase a gift card for onboarding.",
            "Send gift cards to the hiring manager.",
            "Pay with gift cards to unlock the job.",
            "Payment in gift cards is required before training.",
            "Gift cards as payment for the background check.",
        ]
        for text in scams:
            with self.subTest(text=text):
                self.assertTrue(gift_flagged(text), rf.check(text))

    def test_never_ask_warning_is_not_flagged(self):
        text = "We will never ask you to buy gift cards or pay a fee."
        self.assertFalse(gift_flagged(text), rf.check(text))


if __name__ == "__main__":
    unittest.main()
