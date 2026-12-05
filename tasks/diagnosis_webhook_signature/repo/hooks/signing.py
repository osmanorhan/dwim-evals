import hashlib
import hmac

TOLERANCE = 300


class BadSignature(Exception):
    pass


def sign(secret, payload, timestamp):
    message = f"{timestamp}.".encode() + payload
    return hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()


def verify(secrets, payload, header, now):
    fields = dict(part.split("=", 1) for part in header.split(",") if "=" in part)
    if "t" not in fields or "v1" not in fields:
        raise BadSignature("malformed signature header")
    timestamp = int(fields["t"])
    if abs(now - timestamp) > TOLERANCE:
        raise BadSignature("timestamp outside the tolerance")
    expected = sign(secrets[0], payload, timestamp)
    if not hmac.compare_digest(expected, fields["v1"]):
        raise BadSignature("no signature matches")
    return timestamp
