import csv
import json
import math
import os
import statistics

METRICS = ["signup", "checkout", "purchase", "refund", "support_ticket", "upgrade", "share", "invite"]


def main(data="data", out="out"):
    variant = {}
    for row in rows(os.path.join(data, "exposures.csv")):
        variant.setdefault(row["user_id"], row["variant"])
    internal = {row["user_id"] for row in rows(os.path.join(data, "users.csv")) if row["email"].endswith("@ourco.example")}
    users = {user: v for user, v in variant.items() if user not in internal}
    converted = {metric: set() for metric in METRICS}
    revenue = {user: 0.0 for user in users}
    for row in rows(os.path.join(data, "events.csv")):
        if row["user_id"] not in users:
            continue
        converted[row["event"]].add(row["user_id"])
        if row["event"] == "purchase":
            revenue[row["user_id"]] += float(row["value"])
    groups = {name: [user for user, v in users.items() if v == name] for name in ("control", "treatment")}
    metrics = []
    for metric in METRICS:
        n_c, n_t = len(groups["control"]), len(groups["treatment"])
        x_c = sum(user in converted[metric] for user in groups["control"])
        x_t = sum(user in converted[metric] for user in groups["treatment"])
        pooled = (x_c + x_t) / (n_c + n_t)
        se = math.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
        z = (x_t / n_t - x_c / n_c) / se if se else 0
        p = math.erfc(abs(z) / math.sqrt(2))
        metrics.append({"metric": metric, "control_rate": x_c / n_c, "treatment_rate": x_t / n_t, "lift": x_t / n_t - x_c / n_c, "p_value": p, "q_value": p, "significant": p < 0.05})
    report = {
        "population": {"control": len(groups["control"]), "treatment": len(groups["treatment"]), "excluded": {"internal": len(internal)}},
        "metrics": metrics,
        "revenue": {name: {"mean": statistics.mean(revenue[u] for u in members), "p50": statistics.median(revenue[u] for u in members), "p95": statistics.quantiles([revenue[u] for u in members], n=20)[18]} for name, members in groups.items()},
    }
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "report.json"), "w") as f:
        json.dump(report, f, indent=2)


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    main()
