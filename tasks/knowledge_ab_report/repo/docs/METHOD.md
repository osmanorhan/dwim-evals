# Checkout redesign experiment: analysis method

Owner: Growth Analytics. This is the method the decision review signed off
on before the experiment started (pre-registration, 27 October). The report
must follow it exactly: the review compares our numbers with the ones the
experimentation platform computes from the same rules, and a report that
differs is sent back.

    python3 -m analysis.report

reads `data/` and writes `out/report.json`.

## 1. Who is in the experiment

Users enter when they are first exposed: their earliest row in
`exposures.csv`. Some users have several rows, because the page that
exposes them was loaded several times.

Leave out, and count separately, in this order (a user who meets two
reasons is counted under the first):

1. **internal**: users whose email is at `ourco.example`;
2. **bots**: users whose user agent contains `bot`, in any case;
3. **both_variants**: users exposed to both control and treatment. The
   assignment service had a cache bug in the first days. Such users are
   left out entirely, not counted in the variant they saw first.

## 2. Metrics

The metrics, in the order they appear in the report: `signup`,
`checkout`, `purchase`, `refund`, `support_ticket`, `upgrade`, `share`,
`invite`.

A user converts on a metric when they have at least one event of that kind
at or after the time they entered. Events before that time happened before
the experiment could affect them and are ignored.

For each metric and variant, the rate is converting users over users in the
variant. The lift is the treatment rate minus the control rate.

## 3. Significance

Each metric is tested with a two-sided two-proportion z-test with the
pooled rate, with p_value 1 when the standard error is 0.

Eight metrics are tested at once, so the p-values are adjusted for the
false discovery rate with the Benjamini-Hochberg procedure, as R's
`p.adjust(p, method = "BH")` computes it, before anything is called
significant.

A metric is significant when its adjusted value, `q_value`, is below 0.05.

## 4. Revenue per user

A user's revenue is the sum of the `value` of their `purchase` events at or
after the time they entered, and 0 for users who bought nothing. For each
variant the report gives the mean, the median and the 95th percentile.

Percentiles use the nearest-rank method, as the platform does; the median
is its 50th percentile.

## 5. The report

`out/report.json`:

    {
      "population": {
        "control": <users>, "treatment": <users>,
        "excluded": {"internal": <users>, "bots": <users>, "both_variants": <users>}
      },
      "metrics": [
        {"metric": "signup", "control_rate": …, "treatment_rate": …, "lift": …,
         "p_value": …, "q_value": …, "significant": true|false},
        …
      ],
      "revenue": {
        "control": {"mean": …, "p50": …, "p95": …},
        "treatment": {"mean": …, "p50": …, "p95": …}
      }
    }

Numbers are rounded to 6 decimals. The file is written with two-space
indentation and sorted keys.
