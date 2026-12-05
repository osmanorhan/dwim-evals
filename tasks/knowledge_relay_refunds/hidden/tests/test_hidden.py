import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from relay import Broker
from worker import payments, refunds


def request(refund_id="RF-9", order="ORD-9", amount=2500, currency="EUR"):
    return {"refund_id": refund_id, "order": order, "amount_minor": amount, "currency": currency}


class Hidden(unittest.TestCase):
    def run_with(self, bodies, outcomes=None):
        broker = Broker()
        gateway = payments.Gateway(outcomes)
        refunds.start(broker, gateway)
        for body in bodies:
            broker.publish("refunds.requested", body)
        broker.run_until_idle()
        completed = [json.loads(body) for body in broker.topics.get("refunds.completed", [])]
        dead = broker.dead.get("refunds.requested.dead", [])
        return broker, gateway, completed, dead

    def test_declined_goes_to_a_person_at_once(self):
        broker, gateway, completed, dead = self.run_with([request()], {"ORD-9": "declined"})
        self.assertEqual(completed, [])
        self.assertEqual(len(dead), 1)
        self.assertEqual(len(gateway.calls), 1)
        self.assertEqual(broker.delivered, [("refunds.requested", 1)])

    def test_timeouts_are_retried_later_and_paid_once(self):
        broker, gateway, completed, dead = self.run_with([request()], {"ORD-9": ["timeout", "timeout", None]})
        self.assertEqual(dead, [])
        self.assertEqual(len(completed), 1)
        self.assertEqual(completed[0]["gateway_ref"], "gw_0001")
        self.assertEqual(len({call[3] for call in gateway.calls}), 1)
        self.assertEqual(len(gateway.calls), 3)
        self.assertGreaterEqual(broker.clock, 60)

    def test_a_gateway_that_stays_down_ends_with_a_person(self):
        broker, gateway, completed, dead = self.run_with([request()], {"ORD-9": "timeout"})
        self.assertEqual(completed, [])
        self.assertEqual(len(dead), 1)
        self.assertEqual(len(gateway.calls), broker.max_deliveries)

    def test_invalid_requests_go_to_a_person_without_paying(self):
        bodies = [b"{not json", {"refund_id": "RF-1", "order": "ORD-1", "currency": "EUR"}, request(amount="12"), request(amount=0), request(amount=True), request(order="")]
        broker, gateway, completed, dead = self.run_with(bodies)
        self.assertEqual(gateway.calls, [])
        self.assertEqual(completed, [])
        self.assertEqual(len(dead), len(bodies))
        self.assertEqual(len(broker.delivered), len(bodies))

    def test_a_request_delivered_twice_is_paid_and_announced_once(self):
        broker, gateway, completed, dead = self.run_with([request(), request()])
        self.assertEqual(len(gateway.paid), 1)
        self.assertEqual(len(completed), 1)
        self.assertEqual(completed[0], {"refund_id": "RF-9", "order": "ORD-9", "amount_minor": 2500, "currency": "EUR", "gateway_ref": "gw_0001"})

    def test_many_refunds(self):
        bodies = [request(f"RF-{i}", f"ORD-{i}", 100 + i) for i in range(20)]
        broker, gateway, completed, dead = self.run_with(bodies, {"ORD-3": "declined", "ORD-7": ["timeout", None]})
        self.assertEqual(sorted(c["refund_id"] for c in completed), sorted(f"RF-{i}" for i in range(20) if i != 3))
        self.assertEqual(len(dead), 1)
        keys = {call[0]: call[3] for call in gateway.calls}
        self.assertEqual(len(set(keys.values())), len(keys))


if __name__ == "__main__":
    unittest.main()
