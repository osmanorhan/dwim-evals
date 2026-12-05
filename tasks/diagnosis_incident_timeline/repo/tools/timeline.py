import datetime
import json
import os
import re
import sys


def main(logs):
    gateway_5xx = []
    for line in open(os.path.join(logs, "gateway.log")):
        parts = line.split()
        if parts and parts[-2].startswith("5"):
            gateway_5xx.append(parts[0])
    first_order_error = None
    for line in open(os.path.join(logs, "orders.log")):
        if " ERROR " in line:
            first_order_error = line.split()[0]
            break
    report = {
        "first_error": {"gateway": gateway_5xx[0] if gateway_5xx else None, "orders": first_order_error},
        "gateway": {"first_5xx": gateway_5xx[0] if gateway_5xx else None, "last_5xx": gateway_5xx[-1] if gateway_5xx else None, "requests_5xx": len(gateway_5xx)},
    }
    os.makedirs("out", exist_ok=True)
    with open("out/incident.json", "w") as f:
        json.dump(report, f, indent=2)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "logs")
