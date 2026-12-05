# Changelog

## 2.8.0 (Monday)

- JSON parsing moved into `hooks/middleware.py`, so handlers get
  `request.json` instead of parsing the body themselves (#412).
- Started rolling the Payflow webhook secret; both secrets are in
  `PAYFLOW_WEBHOOK_SECRETS` until Wednesday (OPS-1180).

## 2.7.2

- Log the event id of every webhook.
