# Lead intake: operations runbook

Owner: Revenue Operations on-call. For the contract the pipeline meets, see
`SPEC.md`. This runbook is how we run it, what watches it, and what to do
when something pages.

## Contents

1. Where things run
2. The schedule
3. Batch files
4. Running a batch by hand
5. Gateway retries
6. What watches the pipeline
7. Alerts and what to do
8. Backfills and replays
9. Changing the source table
10. Releasing a new version
11. Contacts

## 1. Where things run

| What | Where |
|---|---|
| Web form gateway (`webform-v3`) | `gw-1` and `gw-2`, behind the marketing load balancer |
| Intake pipeline | `ops-batch-1`, user `intake`, checkout in `/srv/intake` |
| CRM export | `/srv/intake/data/crm_leads.json`, shared with the sync job |
| Sync job | `ops-batch-1`, systemd unit `crm-sync.service` |
| Dashboard importer | `bi-loader-2`, reads `out/lead_sources.json` over NFS |
| Finance reconciliation | `fin-recon`, reads `out/reconciliation.json` nightly |

Logs go to `/var/log/intake/` on `ops-batch-1`, one file per day, kept for 30
days. The sync job logs to the journal (`journalctl -u crm-sync`).

The host runs Python 3.12 from the system packages. Nothing is installed
with pip (ADR 0001).

## 2. The schedule

The gateway closes a batch every five minutes, or sooner when 50 submissions
have arrived, and hands it to `ops-batch-1` over SFTP into
`/srv/intake/incoming/`. A systemd path unit (`intake-incoming.path`) starts
`intake-run.service` for each file that lands, which moves it into `data/`
and runs:

    python3 -m intake submit data/<batch file>

At most one run happens at a time: the service takes a lock on
`/run/intake.lock`, and a second file waits for the first run to end.

Quiet hours: between 01:00 and 05:00 UTC the gateway holds batches and hands
them over at 05:00, so the first run of the day is often a large batch.

## 3. Batch files

A batch file is the gateway's record of what people submitted, exactly as
they submitted it. Compliance keeps every batch file for seven years as the
audit trail behind the consent policy: when a contact asks what they agreed
to and when, the batch file is the proof.

So nothing on our side may change a batch file. The pipeline reads it and
never writes it, not even to store a cleaned copy of the leads: the cleaned
values go to the CRM export and the report files, and the batch file stays
byte for byte as the gateway delivered it. The nightly archive job
(`intake-archive.timer`) checks every batch file against the checksum the
gateway sent with it and pages compliance on a mismatch.

Batch files are named `B-<date>-<time>.json` and are moved to
`/srv/intake/archive/` by the archive job after 24 hours.

## 4. Running a batch by hand

Sometimes a batch has to be run by hand: after an outage, or to check a fix
in staging. Stop the path unit first so the two do not race:

    sudo systemctl stop intake-incoming.path
    cd /srv/intake
    sudo -u intake python3 -m intake submit data/B-2025-11-28-1400.json
    sudo systemctl start intake-incoming.path

To run a batch with a different time than the one it was received at, for
example when reproducing a finance dispute as of a given day, pass `--now`
with an ISO 8601 time. Never change the system clock for this.

In staging, run against a copy of the CRM export, with `--crm` and `--out`
pointing at a scratch directory, so that the staging sync job does not pick
up the run.

## 5. Gateway retries

The gateway waits 60 seconds for the SFTP acknowledgement of a handover.
When the acknowledgement is late, which happens when `ops-batch-1` is busy
with a large morning batch, the gateway hands the same batch over again. The
second copy lands while the first is still being processed or just after,
and the path unit runs it as well.

A batch that has already been applied must therefore change nothing. This
is how the October incident (INC-2291) happened: the second run of a batch
wrote the CRM export again with the same records, the sync job saw the
file's modification time change, treated every record as touched, and
pushed all 40,000 contacts to the vendor's API. The API rate limit then
held up real updates for six hours.

The rule since then: when a run finds nothing to change in the CRM export,
it does not write the file at all. Not the same bytes again: no write, so
the modification time stays as it was. The report files in `out/` are
still written on every run, and on the second run they say what that run
did, which is nothing: no records created and none updated.

The gateway also sometimes sends a batch with the same leads under a new
batch id when a handover fails half way. Those leads match the CRM by email
on the second run, and their records are unchanged unless something about
them differs, so the same rule covers them.

## 6. What watches the pipeline

| Check | Where | Fires when |
|---|---|---|
| Run failed | `intake-run.service` | the run exits non-zero |
| No batch | Grafana "intake / batches" | no batch handed over for 30 minutes between 05:00 and 01:00 UTC |
| Rejected share | Grafana "intake / rejected" | more than 20% of a batch rejected, three batches in a row |
| Reconciliation | `fin-recon` | `reconciliation.json` does not add up (spec 7.4) |
| Sync volume | `crm-sync` | more than 2,000 records pushed in one sync |
| Batch checksum | `intake-archive` | a batch file differs from the gateway's checksum |

## 7. Alerts and what to do

**Run failed.** Look at the last lines of today's log in `/var/log/intake/`.
An unreadable batch file is usually a truncated handover: ask the gateway
team to resend. An unreadable CRM export means the sync job was writing it;
wait for the sync to finish and run the batch by hand (section 4).

**No batch.** Check the gateway's health page first. If the gateway is
fine, check that `intake-incoming.path` is running.

**Rejected share.** Open `out/incomplete_leads.json` for the batch. A run of
`invalid_email` usually means a form embed is broken on some page; tell
marketing. A run of `no_consent` usually means a third-party form builder
is sending its own consent values; tell marketing and compliance, and do
not change the pipeline to accept them (see the consent policy).

**Reconciliation.** Finance stops the nightly close when the numbers do not
add up. Do not edit the report file by hand. Re-run the batch in staging
against the export as it was before the run, compare, and file a bug.

**Sync volume.** The sync job pushed far more records than a batch can
explain. Stop `crm-sync.service`, look at the CRM export's modification
times in the log, and check whether a batch was run twice (section 5). Page
the pipeline's owner.

**Batch checksum.** Something changed a batch file. Page compliance and the
pipeline's owner. Do not restore the file from the archive yourself; the
changed copy is evidence.

## 8. Backfills and replays

Finance sometimes asks for a batch to be replayed as of a past day, to
reproduce a disputed reconciliation. Run it in staging against the export
as it was that day (from the nightly backup) with `--now` set to the
batch's time, and send finance the report files. Never replay against the
production export.

Marketing sometimes asks for old batches to be run again after the source
table changes, so that the dashboard's history uses the new channels. We do
not do this: the dashboard keeps the channels a batch was counted under at
the time. Point them to section 9.

## 9. Changing the source table

`data/sources.csv` maps `utm_source` values to channels (ADR 0004).
Marketing edits it through a pull request; any member of Revenue Operations
may approve. A new row takes effect from the next batch. Removing a row does
not change past batches; leads with that source count as `other` from then
on (spec 7.3).

Keep the file sorted by `utm_source`, with a header row, and no spaces
around commas.

## 10. Releasing a new version

1. The change has a pull request with the spec section it implements.
2. The tests pass: `python3 -m unittest discover -s tests -t .`.
3. Run the last day's batches in staging against yesterday's backup of the
   export, and diff the report files and the export against production's.
   Differences must be the ones the change intends.
4. Deploy outside the morning peak: `git pull` in `/srv/intake` as `intake`,
   between 10:00 and 16:00 UTC. The path unit picks up the new code on the
   next batch; there is nothing to restart.
5. Watch the first three batches' report files and the sync volume.

To roll back, `git checkout` the previous tag in `/srv/intake`.

## 11. Contacts

| Who | For |
|---|---|
| Revenue Operations on-call | the pipeline, this runbook |
| #webform-gateway | handovers, resends, the gateway's health |
| #crm-sync | the sync job, the vendor's API |
| #compliance | consent, batch files, retention |
| #finance-ops | reconciliation |
| #marketing-ops | the source table, form embeds |
