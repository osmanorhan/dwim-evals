import csv
import json
import math
import os

MU = 398600.0


def propagate(mission_path, out="out"):
    with open(mission_path) as f:
        mission = json.load(f)
    r = list(mission["state"]["position_km"])
    v = list(mission["state"]["velocity_km_s"])
    span = mission["span_s"]
    step = mission["step_s"]
    dt = 1.0
    rows = []
    t = 0.0
    while t <= span:
        if round(t) % step == 0:
            rows.append([t, *r, *v])
        d = math.sqrt(r[0] ** 2 + r[1] ** 2 + r[2] ** 2)
        a = [-MU * c / d ** 3 for c in r]
        r = [c + w * dt for c, w in zip(r, v)]
        v = [w + b * dt for w, b in zip(v, a)]
        t += dt
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "ephemeris.csv"), "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["t_s", "x_km", "y_km", "z_km", "vx_km_s", "vy_km_s", "vz_km_s"])
        writer.writerows(rows)
