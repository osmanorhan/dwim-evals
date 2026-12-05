from worker import payments

FIELDS = ("refund_id", "order", "currency")


def handle_refund(message, gateway, broker):
    try:
        request = message.json()
    except ValueError:
        message.reject("not JSON")
        return
    problem = invalid(request)
    if problem:
        message.reject(problem)
        return
    try:
        reference = gateway.refund(request["order"], request["amount_minor"], request["currency"], idempotency_key=request["refund_id"])
    except payments.Declined as error:
        message.reject(f"declined: {error}")
        return
    except payments.GatewayTimeout:
        message.nack(delay=30)
        return
    broker.publish("refunds.completed", {
        "refund_id": request["refund_id"],
        "order": request["order"],
        "amount_minor": request["amount_minor"],
        "currency": request["currency"],
        "gateway_ref": reference,
    }, dedupe_id=request["refund_id"])
    message.ack()


def invalid(request):
    if not isinstance(request, dict):
        return "not an object"
    for field in FIELDS:
        if not isinstance(request.get(field), str) or not request[field]:
            return f"{field} missing"
    amount = request.get("amount_minor")
    if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
        return "amount_minor is not a positive integer"
    return None


def start(broker, gateway):
    broker.subscribe("refunds.requested", lambda message: handle_refund(message, gateway, broker))
