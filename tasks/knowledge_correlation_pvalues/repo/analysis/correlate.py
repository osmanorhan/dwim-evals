import csv
import json
import math
import os


def main(data="data", out="out"):
    with open(os.path.join(data, "weekly.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    pairs = json.load(open(os.path.join(data, "pairs.json")))
    teams = list(dict.fromkeys(row["team"] for row in rows))
    report = []
    for team in teams:
        weeks = [row for row in rows if row["team"] == team]
        for x, y in pairs:
            xs = [float(row[x]) for row in weeks]
            ys = [float(row[y]) for row in weeks]
            r = pearson(xs, ys)
            report.append({"team": team, "x": x, "y": y, "n": len(xs), "pearson_r": r})
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "correlations.json"), "w") as f:
        json.dump(report, f, indent=2)


def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    sxx = sum((a - mx) ** 2 for a in xs)
    syy = sum((b - my) ** 2 for b in ys)
    return sxy / math.sqrt(sxx * syy)


if __name__ == "__main__":
    main()
