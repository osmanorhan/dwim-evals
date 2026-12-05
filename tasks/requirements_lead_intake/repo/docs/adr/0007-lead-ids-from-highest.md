# ADR 0007: Lead ids continue from the highest id

Status: accepted, September 2025. Supersedes ADR 0003.

## Context

ADR 0003 numbered new leads by the count of records. In August sales
deleted 31 stale records under the retention rule of the consent policy.
The next batch gave its new leads ids that already belonged to records
still in the CRM, and the sync job merged unrelated people into one
contact. It took two weeks to untangle.

## Decision

A new lead's id is one more than the highest id in the export, whatever
the number of records. Ids are never reused, so a deleted record leaves a
gap for good. Within one batch, new leads take consecutive ids in the
order they appear in the batch.

## Consequences

The last id no longer tells the record count; reconciliation reports the
counts instead (section 7.4 of the spec).
