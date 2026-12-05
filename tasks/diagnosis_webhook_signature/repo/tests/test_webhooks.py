import json
import os
import pathlib
import unittest

from hooks.app import Request, handle

FIXTURES = pathlib.Path(__file__).resolve().parent / "fixtures"


class Webhooks(unittest.TestCase):
    def setUp(self):
        os.environ["PAYFLOW_WEBHOOK_SECRETS"] = "whsec_9f2b6new,whsec_41c0old"
        self.delivery = json.loads((FIXTURES / "delivery.json").read_text())

    def request(self, body=None, signature=None):
        headers = dict(self.delivery["headers"])
        if signature is not None:
            headers["Payflow-Signature"] = signature
        return Request(headers, (body if body is not None else self.delivery["body"]).encode())

    def test_a_delivery_from_payflow_is_accepted(self):
        store = []
        status, reply = handle(self.request(), now=self.delivery["received_at"], store=store)
        self.assertEqual(status, 200, reply)
        self.assertEqual(store[0]["data"]["order"], "ORD-10442")

    def test_an_unsigned_delivery_is_rejected(self):
        status, _ = handle(self.request(signature=""), now=self.delivery["received_at"])
        self.assertEqual(status, 401)

    def test_a_changed_body_is_rejected(self):
        body = self.delivery["body"].replace("4999", "1")
        status, _ = handle(self.request(body=body), now=self.delivery["received_at"])
        self.assertEqual(status, 401)


if __name__ == "__main__":
    unittest.main()
