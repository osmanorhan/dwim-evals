import json
import unittest

from relay import Broker
from worker import payments, refunds


class Refunds(unittest.TestCase):
    def test_a_refund_is_paid_and_announced(self):
        broker = Broker()
        gateway = payments.Gateway()
        refunds.start(broker, gateway)
        broker.publish("refunds.requested", {"refund_id": "RF-1", "order": "ORD-1", "amount_minor": 1999, "currency": "EUR"})
        broker.run_until_idle()
        self.assertEqual(len(gateway.calls), 1)
        completed = [json.loads(body) for body in broker.topics["refunds.completed"]]
        self.assertEqual(completed[0]["refund_id"], "RF-1")
        self.assertEqual(completed[0]["gateway_ref"], "gw_0001")


if __name__ == "__main__":
    unittest.main()
