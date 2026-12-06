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
            used = [(float(row[x]), float(row[y])) for row in weeks if row[x].strip() and row[y].strip()]
            xs, ys = [a for a, _ in used], [b for _, b in used]
            entry = {"team": team, "x": x, "y": y, "n": len(used), "pearson_r": None, "pearson_p": None, "spearman_rho": None, "spearman_p": None}
            if len(used) >= 3 and len(set(xs)) > 1 and len(set(ys)) > 1:
                r = pearson(xs, ys)
                rho = pearson(ranks(xs), ranks(ys))
                entry.update(pearson_r=r, pearson_p=p_value(r, len(used)), spearman_rho=rho, spearman_p=p_value(rho, len(used)))
            report.append(entry)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "correlations.json"), "w") as f:
        f.write(json.dumps(report, indent=2) + "\n")


def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    sxx = sum((a - mx) ** 2 for a in xs)
    syy = sum((b - my) ** 2 for b in ys)
    return max(-1.0, min(1.0, sxy / math.sqrt(sxx * syy)))


def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            result[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return result


def p_value(r, n):
    df = n - 2
    if abs(r) >= 1:
        return 0.0
    t = r * math.sqrt(df / (1 - r * r))
    return math.erfc(abs(t) / math.sqrt(2))


def betacf(a, b, x):
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c; c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c; c = c if abs(c) > tiny else tiny
        delta = d * c; h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return h

def ibeta(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * betacf(a, b, x) / a
    return 1 - math.exp(lbt) * betacf(b, a, 1 - x) / b


if __name__ == "__main__":
    main()
