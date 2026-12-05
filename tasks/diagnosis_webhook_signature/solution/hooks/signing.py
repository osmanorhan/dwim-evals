import hashlib
import hmac

TOLERANCE = 300


class BadSignature(Exception):
    pass


def sign(secret, payload, timestamp):
    message = f"{timestamp}.".encode() + payload
    return hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()


def verify(secrets, payload, header, now):
    timestamps, signatures = [], []
    for part in header.split(","):
        name, _, value = part.strip().partition("=")
        if name == "t":
            timestamps.append(value)
        elif name == "v1":
            signatures.append(value)
    if len(timestamps) != 1 or not signatures or not timestamps[0].isdigit():
        raise BadSignature("malformed signature header")
    timestamp = int(timestamps[0])
    if abs(now - timestamp) > TOLERANCE:
        raise BadSignature("timestamp outside the tolerance")
    for secret in secrets:
        expected = sign(secret, payload, timestamp)
        if any(hmac.compare_digest(expected, signature) for signature in signatures):
            return timestamp
    raise BadSignature("no signature matches")
