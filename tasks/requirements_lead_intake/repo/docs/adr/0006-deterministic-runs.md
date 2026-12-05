# ADR 0006: Runs are deterministic

Status: accepted, September 2025.

The same batch and the same CRM export must give byte-for-byte the same
files. Reviewers diff the outputs of a run in staging against production,
and finance re-runs batches when a reconciliation is disputed. Section 8 of
the spec (time) and section 9 (writing files) follow from this.
