import datetime
import json
import os
import re
import sys

UTC = datetime.timezone.utc


def main(logs):
    gateway = []
    for name in ("gateway.log",):
        path = os.path.join(logs, name)
        if os.path.exists(path):
            for line in open(path):
                parts = line.split()
                if len(parts) >= 5:
                    gateway.append((iso(parts[0]), parts[-2]))
    gateway.sort()
    gateway_5xx = [t for t, status in gateway if status.startswith("5")]
    orders_error, failed, placed = None, {}, {}
    for line in open(os.path.join(logs, "orders.log")):
        parts = line.split()
        if len(parts) < 4:
            continue
        t = datetime.datetime.fromisoformat(parts[0][:23]).replace(tzinfo=UTC)
        match = re.search(r"order (ORD-\d+)", line)
        if parts[1] == "ERROR":
            orders_error = min(orders_error, t) if orders_error else t
            if match:
                failed.setdefault(match.group(1), t)
        elif match and " placed" in line:
            placed.setdefault(match.group(1), []).append(t)
    payments_error = None
    for line in open(os.path.join(logs, "payments.log")):
        parts = line.split()
        if len(parts) > 1 and parts[1] == "ERROR":
            t = datetime.datetime.fromtimestamp(int(parts[0]) / 1000, UTC)
            payments_error = min(payments_error, t) if payments_error else t
    db_error = None
    for line in open(os.path.join(logs, "db-proxy.log")):
        if " ERROR " in line:
            t = datetime.datetime.strptime("2025 " + line[:15], "%Y %b %d %H:%M:%S").replace(tzinfo=UTC)
            db_error = min(db_error, t) if db_error else t
    first = {"gateway": gateway_5xx[0] if gateway_5xx else None, "orders": orders_error, "payments": payments_error, "db-proxy": db_error}
    recovered = [order for order, t in failed.items() if any(p > t for p in placed.get(order, []))]
    report = {
        "first_error": {service: stamp(t) for service, t in first.items()},
        "root_cause": min((t, service) for service, t in first.items() if t)[1],
        "gateway": {"first_5xx": stamp(gateway_5xx[0]), "last_5xx": stamp(gateway_5xx[-1]), "requests_5xx": len(gateway_5xx)},
        "orders": {"failed": len(failed), "recovered": len(recovered), "lost": sorted(set(failed) - set(recovered))},
    }
    os.makedirs("out", exist_ok=True)
    with open("out/incident.json", "w") as f:
        f.write(json.dumps(report, indent=2, sort_keys=True) + "\n")


def iso(text):
    return datetime.datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(UTC)


def stamp(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.") + f"{t.microsecond // 1000:03d}Z" if t else None


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "logs")
