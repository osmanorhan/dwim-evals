import unittest

from notify.dispatch import send


class DispatchTest(unittest.TestCase):
    def test_email_and_push(self):
        user = {"id": 1, "name": "Ada", "email": "ada@example.com", "device": "d1", "channels": ["email", "push"]}
        outbox = send("order_shipped", user, order="A-17", carrier="DHL")
        self.assertEqual(outbox.bodies("push"), ["Order A-17 shipped with DHL"])
        self.assertEqual(len(outbox.bodies("email")), 1)

    def test_webhook(self):
        user = {"id": 2, "name": "Partner", "url": "https://hooks.example.com", "channels": ["webhook"]}
        outbox = send("refund_issued", user, order="B-2", amount="12.00")
        self.assertEqual(outbox.bodies("webhook"), ['{"event": "refund_issued", "data": {"amount": "12.00", "order": "B-2"}}'])
