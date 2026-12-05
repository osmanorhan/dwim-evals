# Job schedules

Customers schedule exports and reports in their own time zone, as a time
of day and a pattern of days. The scheduler stores the next run times in
UTC; `scheduler/plan.py` computes them.

## A schedule

    {"time": "02:30", "zone": "Europe/Berlin", "days": "daily"}

- `time`: local wall-clock time, `HH:MM`.
- `zone`: an IANA time zone name.
- `days`: one of
  - `daily`;
  - `weekdays`: Monday to Friday;
  - `monthly:<n>`: the n-th day of each month, 1 to 31. In a month with
    fewer than n days, the job runs on the month's last day instead; it is
    never skipped.

## Local times that do not exist or exist twice

Customers think in wall-clock time, so a job set for 02:30 runs when the
customer's clock says 02:30. Twice a year that needs a rule:

- When clocks go forward (in Berlin, on the last Sunday of March, from
  02:00 straight to 03:00), local times in the gap do not exist. A job set
  for a time in the gap runs at the moment the clocks change: 03:00 local
  time, which is 01:00 UTC in Berlin.
- When clocks go back (the last Sunday of October, from 03:00 back to
  02:00), local times between 02:00 and 03:00 happen twice. The job runs
  once, at the first of the two.

## The function

    next_runs(schedule, after, count)

returns the next `count` run times strictly after `after` (a UTC time as
`YYYY-MM-DDTHH:MM:SSZ`), in order, as UTC strings in the same format.
