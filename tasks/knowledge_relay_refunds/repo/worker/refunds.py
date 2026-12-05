from worker import payments


def handle_refund(message, gateway, broker):
    raise NotImplementedError


def start(broker, gateway):
    broker.subscribe("refunds.requested", lambda message: handle_refund(message, gateway, broker))
