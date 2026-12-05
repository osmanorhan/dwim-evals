# Lead intake: batch processing specification

Owner: Revenue Operations. Status: approved, v3.2. Applies to `intake/`.

## 1. Background

The marketing site collects demo requests and contact forms through the
webform gateway (`webform-v3`). The gateway does not talk to the CRM. It
collects submissions for a few minutes and hands them over as a batch file,
one JSON document per batch, which Operations drops into `data/` and runs
through the intake pipeline:

    python3 -m intake submit data/lead_input.json

The pipeline cleans the submissions, matches them against the CRM export in
`data/crm_leads.json`, writes the CRM file back with new and updated leads,
and writes a set of report files to `out/` that the CRM sync job, the
marketing dashboard and the finance reconciliation read. Each of those
consumers is strict about its file: if a file is missing or malformed, the
consumer stops and pages the on-call engineer.

Version 2 of the pipeline only produced `out/submission.json` and updated
the CRM. Version 3 adds the three report files and tightens several rules
that caused incidents in Q3. Sections 4 to 9 are the contract.

## 2. The batch file

A batch is a JSON object:

| Field | Type | Meaning |
|---|---|---|
| `batchId` | string | Unique per batch, assigned by the gateway |
| `receivedAt` | string | ISO 8601 UTC time the gateway closed the batch |
| `gateway` | string | Gateway version, informational |
| `leads` | array | The submissions, in the order they arrived |

Each lead has `formId`, `name`, `email`, `phone`, `company`, `consent`,
`utm_source` and `message`. Any of them may be missing or empty; the gateway
does no validation beyond checking that the body is JSON.

The batch file belongs to the gateway's audit trail. Compliance keeps it as
received, so the pipeline treats it as read-only.

## 3. The CRM export

`data/crm_leads.json` is a JSON array of lead records:

| Field | Meaning |
|---|---|
| `id` | `L` followed by six digits |
| `name`, `email`, `phone`, `company` | Contact details, cleaned as in section 4 |
| `sources` | Sorted list of distinct channels the lead came through |
| `createdAt` | When the record was created |
| `lastSeenAt` | The last time the lead submitted a form |
| `notes` | Free text kept by sales; the pipeline never changes it |

Records are kept sorted by `id`. Ids are not contiguous: records deleted by
sales leave gaps, and ids are never reused.

## 4. Cleaning

Every lead is cleaned before anything else is decided about it.

- **Name**: surrounding whitespace removed, inner runs of whitespace
  collapsed to one space. A name that is empty after this is missing.
- **Email**: surrounding whitespace removed and lowercased. Plus-tags are
  kept (`ada+demo@acme.example` stays as it is). An email is valid when it has
  exactly one `@`, something before it, and a domain after it that contains
  a dot. An empty email is missing, which is reported differently from an
  invalid one.
- **Phone**: stored in E.164 form, `+` and digits only. A number written
  with ten digits and no country code is a North American number and gets
  `+1`. A number that already starts with `+` keeps its country code; only
  spaces, dots, dashes and brackets are removed. A phone that cannot be
  made into E.164 is dropped (stored as an empty string); it does not make
  the lead incomplete.
- **Company**: surrounding whitespace removed.
- **Consent**: only the JSON value `true` counts as consent. A missing
  `consent` field is not consent.

## 5. Which leads are accepted

A lead is accepted when it has a name, a valid email and consent. A lead
that is not accepted is *incomplete*: it is not written to the CRM, and it
is listed in `out/incomplete_leads.json` (section 7.2) with every reason
that applies, not just the first.

Within one batch the same person sometimes submits twice. A lead whose
cleaned email is the same as that of an accepted lead earlier in the same
batch is a *duplicate*: it is not processed again, and it is counted in the
reconciliation (section 7.4).

## 6. Matching and updating the CRM

An accepted lead is matched against the CRM by cleaned email, and only by
email.

- **Match**: the existing record is updated. `lastSeenAt` becomes the
  batch's time (section 8). The lead's channel (section 7.3) is added to
  `sources` if it is not already there, keeping the list sorted. Name,
  phone and company are filled in only where the CRM record has an empty
  value; the CRM's own values win, since sales may have corrected them.
  `notes` is never touched.
- **No match**: a new record is created with the next id. The next id is
  one more than the highest id in the CRM, not one more than the number of
  records (see section 3: ids have gaps and are never reused). `createdAt`
  and `lastSeenAt` are both the batch's time, `sources` is the lead's
  channel, `notes` is empty.

A match whose record would end up exactly as it was (same channel already
listed, nothing to fill in, and `lastSeenAt` already the batch's time) is
*unchanged*.

## 7. Output files

All output files go to `out/`, which the pipeline creates if needed. They
are written as described in section 9.

### 7.1 `out/submission.json`

The batch summary the CRM sync job reads first:

```json
{
  "accepted": 12,
  "batchId": "B-2025-11-28-1400",
  "rejected": 0,
  "status": "ready_for_crm",
  "submittedAt": "2025-11-28T14:00:03Z",
  "total": 12
}
```

`total` is the number of leads in the batch, `accepted` the number accepted
(duplicates included, since they were accepted before being found to be
duplicates), and `rejected` the number of incomplete leads. `status` is
`ready_for_crm` when nothing was rejected and `needs_review` otherwise. The
sync job holds a batch that needs review for a person to look at.

### 7.2 `out/incomplete_leads.json`

An array with one entry per incomplete lead, in batch order:

```json
{"formId": "F-5012", "reasons": ["missing_email"]}
```

The reason codes are exactly these, listed in this order when more than one
applies: `missing_name`, `missing_email`, `invalid_email`, `no_consent`.

### 7.3 `out/lead_sources.json`

The marketing dashboard's channel counts for the accepted leads of the
batch, duplicates excluded. A lead's channel comes from its `utm_source`
through `data/sources.csv`. A `utm_source` that is empty, missing, or not in
the table is the channel `other`; it is never dropped. The file is an array
of `{"channel": ..., "leads": n}`, by count, highest first, and by channel
name where counts are equal. Channels with no leads are left out.

### 7.4 `out/reconciliation.json`

What finance checks the CRM file against:

| Field | Meaning |
|---|---|
| `crm_before` | Records in the CRM before the run |
| `crm_after` | Records in the CRM after the run |
| `created` | New records |
| `updated` | Matched records that changed |
| `unchanged` | Matched records that did not change |
| `duplicates` | Duplicates within the batch |
| `rejected` | Incomplete leads |

Finance's check is that `crm_after` equals `crm_before` plus `created`, and
that `created + updated + unchanged + duplicates + rejected` equals the
batch's `total`. A file that does not add up stops the reconciliation.

## 8. Time

Every time the pipeline writes (`submittedAt`, `createdAt`, `lastSeenAt`)
is the batch's `receivedAt`, unless the operator passes `--now` with an ISO
8601 time, which then takes its place. The pipeline never reads the system
clock: a batch that is run again, or run in the test environment, must give
the same files.

## 9. Writing files

JSON files are written with two-space indentation, keys sorted, and a
newline at the end, so that the diffs reviewers look at stay small. The CRM
file stays sorted by `id`.

## 10. Operational notes

The gateway retries a batch handover when it does not get an
acknowledgement in time, so the same batch is sometimes run twice. This
caused the October incident, in which the second run rewrote the CRM file,
the sync job saw a modified file and pushed every record again. Running a
batch that has already been applied must therefore leave
`data/crm_leads.json` exactly as it is: same bytes, and not written at all,
since the sync job watches the file's modification time. The report files in
`out/` are written on every run; on the second run they describe what that
run did (everything unchanged).

The pipeline exits with status 0 when it has written all files, including
when some leads were rejected. It exits non-zero only when it could not do
its job: an unreadable batch or CRM file.

## 11. Changelog

- **3.2**: phone numbers without a country code are North American
  (`+1`); the earlier rule of dropping them lost 30% of US phone numbers.
- **3.1**: `other` channel for unknown sources; the dashboard's totals did
  not match the batch.
- **3.0**: report files, duplicate handling, the read-only batch file, and
  ids from the highest id (the old count-based ids collided after sales
  deleted records in August).
- **2.4**: emails lowercased before matching.
