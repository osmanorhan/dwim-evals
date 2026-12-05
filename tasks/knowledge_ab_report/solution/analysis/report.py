import csv
import json
import math
import os

METRICS = ["signup", "checkout", "purchase", "refund", "support_ticket", "upgrade", "share", "invite"]


def main(data="data", out="out"):
    entered, seen = {}, {}
    for row in rows(os.path.join(data, "exposures.csv")):
        user = row["user_id"]
        seen.setdefault(user, set()).add(row["variant"])
        if user not in entered or row["exposed_at"] < entered[user][1]:
            entered[user] = (row["variant"], row["exposed_at"])
    people = {row["user_id"]: row for row in rows(os.path.join(data, "users.csv"))}
    excluded = {"internal": 0, "bots": 0, "both_variants": 0}
    users = {}
    for user, (variant, at) in entered.items():
        person = people.get(user, {})
        if person.get("email", "").lower().endswith("@ourco.example"):
            excluded["internal"] += 1
        elif "bot" in person.get("user_agent", "").lower():
            excluded["bots"] += 1
        elif len(seen[user]) > 1:
            excluded["both_variants"] += 1
        else:
            users[user] = (variant, at)
    converted = {metric: set() for metric in METRICS}
    revenue = {user: 0.0 for user in users}
    for row in rows(os.path.join(data, "events.csv")):
        user = row["user_id"]
        if user not in users or row["at"] < users[user][1] or row["event"] not in converted:
            continue
        converted[row["event"]].add(user)
        if row["event"] == "purchase":
            revenue[user] += float(row["value"])
    groups = {name: [user for user, (variant, _) in users.items() if variant == name] for name in ("control", "treatment")}
    metrics = []
    for metric in METRICS:
        n_c, n_t = len(groups["control"]), len(groups["treatment"])
        x_c = sum(user in converted[metric] for user in groups["control"])
        x_t = sum(user in converted[metric] for user in groups["treatment"])
        pooled = (x_c + x_t) / (n_c + n_t)
        se = math.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
        p = math.erfc(abs((x_t / n_t - x_c / n_c) / se) / math.sqrt(2)) if se else 1.0
        metrics.append({"metric": metric, "control_rate": x_c / n_c, "treatment_rate": x_t / n_t, "lift": x_t / n_t - x_c / n_c, "p_value": p})
    for metric, q in zip(metrics, adjusted([metric["p_value"] for metric in metrics])):
        metric["q_value"] = q
        metric["significant"] = q < 0.05
    report = {
        "population": {"control": len(groups["control"]), "treatment": len(groups["treatment"]), "excluded": excluded},
        "metrics": metrics,
        "revenue": {name: summary([revenue[user] for user in members]) for name, members in groups.items()},
    }
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "report.json"), "w") as f:
        f.write(json.dumps(rounded(report), indent=2, sort_keys=True) + "\n")


def adjusted(p_values):
    m = len(p_values)
    order = sorted(range(m), key=lambda i: p_values[i])
    q = [0.0] * m
    smallest = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        smallest = min(smallest, p_values[i] * m / rank)
        q[i] = smallest
    return q


def summary(values):
    ordered = sorted(values)
    return {"mean": sum(values) / len(values), "p50": rank(ordered, 50), "p95": rank(ordered, 95)}


def rank(ordered, percent):
    return ordered[max(1, math.ceil(percent / 100 * len(ordered))) - 1]


def rounded(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {key: rounded(item) for key, item in value.items()}
    if isinstance(value, list):
        return [rounded(item) for item in value]
    return value


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    main()
