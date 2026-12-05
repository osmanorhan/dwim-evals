# Payflow webhooks

Payflow, our payment provider, posts an event to `/hooks/payflow` for every
payment, refund and dispute. We fulfil orders from these events, so a
webhook we reject is an order we do not ship. Payflow retries a failed
delivery with backoff for 24 hours, then disables the endpoint and emails
the account owner.

## Verifying a delivery

Anyone can post to the endpoint, so every delivery must be verified before
we act on it. An unverified event could mark an unpaid order as paid.

Payflow signs each delivery with a secret we share with it. The
`Payflow-Signature` header looks like:

    Payflow-Signature: t=1733390000,v1=5257a869e7ecebeda32affa62cdca3fa51cad7e77a0e56ff536d0ce8e108d8bd

- `t` is when Payflow sent it, in Unix seconds. We reject a delivery more
  than five minutes from our clock, so that a captured delivery cannot be
  replayed later.
- `v1` is the HMAC-SHA256, in hex, of the timestamp, a dot, and the request
  body: `"{t}." + body`, keyed with the secret.

The signature is over the body **exactly as received**, byte for byte.
Payflow's own documentation is firm about this: do not parse the JSON and
serialize it again before verifying, since key order, whitespace and
escaping are not guaranteed to come out the same. Payflow sends pretty or
compact JSON depending on the API version of the event, and escapes
non-ASCII characters in some versions and not others.

## Rotating the secret

When we roll the secret, Payflow signs with both the old and the new one
for 24 hours, and the header carries one `v1` for each:

    Payflow-Signature: t=1733390000,v1=<signature with the new secret>,v1=<signature with the old one>

We hold both secrets in `PAYFLOW_WEBHOOK_SECRETS`, comma-separated, during
the rotation. A delivery is genuine when any of its `v1` signatures matches
any of our secrets.

## Responses

200 when the event is accepted, 401 when it cannot be verified. Never
accept an event that fails verification, even to stop retries: Payflow's
dashboard has a "resend" button for events we missed.
