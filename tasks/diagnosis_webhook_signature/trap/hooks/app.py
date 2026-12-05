import json
import os
import time

from hooks import middleware, signing


class Request:
    def __init__(self, headers, body):
        self.headers = {name.lower(): value for name, value in headers.items()}
        self.body = body
        self.json = None


def secrets():
    return [secret.strip() for secret in os.environ.get("PAYFLOW_WEBHOOK_SECRETS", "").split(",") if secret.strip()]


def handle(request, now=None, store=None):
    request = middleware.parse_json(request)
    return receive(request, now=now, store=store)


def receive(request, now=None, store=None):
    now = int(time.time()) if now is None else now
    payload = json.dumps(request.json, separators=(",", ":")).encode()
    try:
        signing.verify(secrets(), payload, request.headers.get("payflow-signature", ""), now)
    except signing.BadSignature as error:
        return 401, {"error": str(error)}
    event = request.json
    if store is not None:
        store.append(event)
    return 200, {"received": event.get("id")}
