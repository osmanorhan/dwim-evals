# Refund worker

Support agents request refunds in the back office, which publishes a
request to the `refunds.requested` topic:

    {"refund_id": "RF-1001", "order": "ORD-77", "amount_minor": 1999, "currency": "EUR"}

The refund worker (`worker/refunds.py`) takes each request, refunds it
through the payment gateway, and announces the refund on
`refunds.completed`, where the email service and the ledger pick it up:

    {"refund_id": "RF-1001", "order": "ORD-77", "amount_minor": 1999, "currency": "EUR", "gateway_ref": "<the gateway's id for the refund>"}

What must hold:

- A refund is paid out at most once, and announced exactly once.
- A refund the gateway declines (`payments.Declined`: the card is closed,
  the charge was already refunded, the amount is more than was charged)
  will not succeed if tried again. It goes to a person.
- A gateway timeout (`payments.GatewayTimeout`) is temporary. The refund
  is tried again 30 seconds later.
- A request that is not valid (not JSON, a field missing or empty, an amount that
  is not a positive integer) goes to a person.

`worker/payments.py` is the gateway client. Its `refund(order,
amount_minor, currency, idempotency_key)` returns the gateway's reference.
The gateway treats two refunds with the same idempotency key as one.
