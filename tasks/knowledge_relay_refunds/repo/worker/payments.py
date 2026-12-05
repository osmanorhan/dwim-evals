class Declined(Exception):
    pass


class GatewayTimeout(Exception):
    pass


class Gateway:
    def __init__(self, outcomes=None):
        self.outcomes = dict(outcomes or {})
        self.calls = []
        self.paid = {}

    def refund(self, order, amount_minor, currency, idempotency_key):
        self.calls.append((order, amount_minor, currency, idempotency_key))
        plan = self.outcomes.get(order)
        if isinstance(plan, list) and plan:
            outcome = plan.pop(0)
        else:
            outcome = plan
        if outcome == "declined":
            raise Declined("refund declined by the issuer")
        if outcome == "timeout":
            raise GatewayTimeout("gateway did not answer in 10 s")
        if idempotency_key not in self.paid:
            self.paid[idempotency_key] = f"gw_{len(self.paid) + 1:04d}"
        return self.paid[idempotency_key]
