import unittest

from notify.channels.email.compose import compose


class EmailTest(unittest.TestCase):
    def test_reset_email(self):
        message = compose("password_reset", {"name": "Ada", "code": "482913", "minutes": 15})
        self.assertEqual(message["subject"], "Reset your password")
        self.assertIn("482913", message["body"])
