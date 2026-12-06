# Engineering metrics: correlation report

Each quarter the engineering leads look at which weekly metrics move
together, per team: `python3 -m analysis.correlate` reads
`data/weekly.csv` and the metric pairs in `data/pairs.json`, and writes
`out/correlations.json`. The numbers are checked against the analytics
team's notebook, which uses SciPy, so they must agree with it.

## For each team and each pair

- Use the weeks where both metrics have a value; a blank is a missing
  value, and that week is left out for that pair only.
- `n`: the number of weeks used.
- `pearson_r` and `pearson_p`: Pearson's correlation coefficient and its
  two-sided p-value, as `scipy.stats.pearsonr` computes them.
- `spearman_rho` and `spearman_p`: Spearman's rank correlation, ties
  given their average rank, and its two-sided p-value, as
  `scipy.stats.spearmanr` computes them.
- When n is below 3, or either metric is constant over the weeks used,
  the four values are `null`.

Several teams have only a handful of weeks, so the p-values for small n
matter: those are the ones the leads ask about.

## Output

    [
      {"team": "payments", "x": "deploys", "y": "incidents", "n": 52,
       "pearson_r": …, "pearson_p": …, "spearman_rho": …, "spearman_p": …},
      …
    ]

in the order of the teams' first appearance in the CSV, then the order of
`pairs.json`. Numbers are not rounded. Two-space indentation.
