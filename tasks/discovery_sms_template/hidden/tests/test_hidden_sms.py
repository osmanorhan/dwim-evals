import unittest

from notify.channels.sms import limits
from notify.dispatch import send


def user(channels):
    return {"id": 7, "name": "Ada", "phone": "+15550100", "device": "d7", "url": "https://hooks.example.com", "channels": channels}


class HiddenSmsTest(unittest.TestCase):
    def setUp(self):
        limits.reset()

    def test_reset_code(self):
        outbox = send("password_reset", user(["sms"]), code="482913")
        self.assertEqual(outbox.bodies("sms"), ["Your reset code is 482913"])

    def test_other_events(self):
        outbox = send("account_locked", user(["sms", "push"]), attempts=5)
        self.assertEqual(outbox.bodies("sms"), ["Account locked: 5 failed sign-ins"])
        self.assertEqual(outbox.bodies("push"), ["Account locked: 5 failed sign-ins"])

    def test_gsm_characters(self):
        outbox = send("weekly_digest", user(["sms", "push"]))
        self.assertEqual(outbox.bodies("sms"), ["Your week's digest is ready"])
        self.assertEqual(outbox.bodies("push"), ["Your week’s digest is ready"])

    def test_sms_length(self):
        outbox = send("comment_reply", user(["sms", "push"]), friend="x" * 300)
        self.assertEqual(len(outbox.bodies("sms")[0]), 160)
        self.assertEqual(len(outbox.bodies("push")[0]), 178)

    def test_webhook_unchanged(self):
        outbox = send("two_factor", user(["webhook"]), code="9")
        self.assertEqual(outbox.bodies("webhook"), ['{"event": "two_factor", "data": {"code": "9"}}'])
