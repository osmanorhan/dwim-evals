import json
import os
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from hooks.app import Request, handle
from hooks.signing import sign

NEW, OLD = "whsec_9f2b6new", "whsec_41c0old"
T = 1733390000
EVENT = {"type": "payment.succeeded", "id": "evt_7Lq", "data": {"order": "ORD-20001", "amount": 1250, "currency": "EUR", "customer": "Zoë Müller"}}


def delivery(body, secrets=(NEW, OLD), t=T):
    header = ",".join([f"t={t}"] + [f"v1={sign(secret, body, t)}" for secret in secrets])
    return Request({"Content-Type": "application/json", "Payflow-Signature": header}, body)


class Hidden(unittest.TestCase):
    def setUp(self):
        os.environ["PAYFLOW_WEBHOOK_SECRETS"] = f"{NEW},{OLD}"

    def accepted(self, request, now=T + 3):
        store = []
        status, reply = handle(request, now=now, store=store)
        return status == 200 and len(store) == 1 and store[0]["data"]["order"] == "ORD-20001"

    def test_pretty_json(self):
        self.assertTrue(self.accepted(delivery(json.dumps(EVENT, indent=2).encode())))

    def test_unescaped_unicode(self):
        self.assertTrue(self.accepted(delivery(json.dumps(EVENT, ensure_ascii=False).encode())))

    def test_escaped_unicode_and_other_key_order(self):
        reordered = {"data": EVENT["data"], "id": EVENT["id"], "type": EVENT["type"]}
        self.assertTrue(self.accepted(delivery(json.dumps(reordered).encode())))

    def test_signed_with_either_secret_in_either_order(self):
        body = json.dumps(EVENT, separators=(",", ":")).encode()
        for secrets in ((NEW,), (OLD,), (OLD, NEW), (NEW, OLD)):
            self.assertTrue(self.accepted(delivery(body, secrets)), secrets)

    def test_one_secret_after_the_rotation(self):
        os.environ["PAYFLOW_WEBHOOK_SECRETS"] = NEW
        body = json.dumps(EVENT, indent=2).encode()
        self.assertTrue(self.accepted(delivery(body, (NEW,))))
        self.assertFalse(self.accepted(delivery(body, (OLD,))))

    def test_forged_tampered_replayed_and_unsigned_are_rejected(self):
        body = json.dumps(EVENT, indent=2).encode()
        self.assertFalse(self.accepted(delivery(body, ("whsec_guess",))))
        good = delivery(body)
        tampered = Request(good.headers, body.replace(b"1250", b"1"))
        self.assertFalse(self.accepted(tampered))
        self.assertFalse(self.accepted(delivery(body), now=T + 301))
        self.assertFalse(self.accepted(Request({"Content-Type": "application/json"}, body)))
        self.assertFalse(self.accepted(Request({"Content-Type": "application/json", "Payflow-Signature": f"t={T}"}, body)))


if __name__ == "__main__":
    unittest.main()
