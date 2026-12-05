# Postmortem data: checkout outage, 4 December

The postmortem review wants numbers it can trust, computed from the logs,
not read off dashboards. `tools/timeline.py` computes them from the logs
in `logs/` and writes `out/incident.json`:

    python3 tools/timeline.py logs

## The logs

| File | Service | Time stamps |
|---|---|---|
| `gateway.log`, `gateway.log.1` | the API gateway's access log, rotated: `.1` is the older half | ISO 8601 UTC, `Z` |
| `orders.log` | the orders service | ISO 8601 with the host's offset; the orders hosts run on Europe/Berlin time |
| `payments.log` | the payments service | Unix epoch milliseconds |
| `db-proxy.log` | the database connection proxy | syslog: `Dec  4 14:02:16`, UTC, no year (the year is 2025) |

A gateway line is `<time> <request id> "<method> <path>" <status> <duration>`.

## What `out/incident.json` contains

All times are UTC, written as `2025-12-04T14:02:16.000Z`: milliseconds,
always three digits, and `Z`.

    {
      "first_error": {"gateway": …, "orders": …, "payments": …, "db-proxy": …},
      "root_cause": "<service>",
      "gateway": {"first_5xx": …, "last_5xx": …, "requests_5xx": <n>},
      "orders": {"failed": <n>, "recovered": <n>, "lost": ["ORD-…", …]}
    }

- `first_error`: for each service, the time of its first error. For the
  gateway an error is a response with a 5xx status; for the others it is a
  line at level `ERROR`. Warnings are not errors.
- `root_cause`: the service with the earliest first error.
- `gateway.first_5xx` and `last_5xx`: the first and last 5xx response in
  the logs; `requests_5xx` how many there were, all paths.
- `orders`: an order can be tried again by the customer, and the retry
  logs the same order id. `failed` is the number of distinct orders that
  failed at least once; `recovered` how many of those were placed later;
  `lost` the ones never placed, sorted. These are the customers support
  will contact, so the list has to be exact.

The file is written with two-space indentation and sorted keys.
