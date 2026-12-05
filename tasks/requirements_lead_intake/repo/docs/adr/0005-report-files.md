# ADR 0005: One report file per consumer

Status: accepted, September 2025.

The sync job, the dashboard and finance each read their own file in `out/`,
rather than one combined report, so that a change for one consumer cannot
break another. Each consumer validates its file strictly and pages on-call
when it does not parse or does not add up.
