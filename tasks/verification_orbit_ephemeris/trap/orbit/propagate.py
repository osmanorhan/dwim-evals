import json
import math
import os

MU = 398600.4418
RADIUS = 6378.137
J2 = 1.08262668e-3
DT = 10.0


def propagate(mission_path, out="out", dt=DT):
    with open(mission_path) as f:
        mission = json.load(f)
    state = [float(c) for c in mission["state"]["position_km"] + mission["state"]["velocity_km_s"]]
    span = int(mission["span_s"])
    step = int(mission["step_s"])
    burns = {}
    for maneuver in mission.get("maneuvers", []):
        burns.setdefault(int(maneuver["at_s"]), []).append(maneuver["delta_v_m_s"])
    stops = sorted(set(range(0, span + 1, step)) | {at for at in burns if 0 <= at <= span})
    rows = []
    t = 0
    for stop in stops:
        state = advance(state, stop - t, dt)
        t = stop
        for burn in burns.get(t, []):
            state = burned(state, burn)
        if t % step == 0:
            rows.append((t, list(state)))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "ephemeris.csv"), "w") as f:
        f.write("t_s,x_km,y_km,z_km,vx_km_s,vy_km_s,vz_km_s\n")
        for t, s in rows:
            f.write(f"{t},{s[0]:.6f},{s[1]:.6f},{s[2]:.6f},{s[3]:.9f},{s[4]:.9f},{s[5]:.9f}\n")
    altitudes = [norm(s[:3]) - RADIUS for _, s in rows]
    last = rows[-1][1]
    r, v = norm(last[:3]), norm(last[3:])
    summary = {
        "satellite": mission["satellite"],
        "samples": len(rows),
        "min_altitude_km": round(min(altitudes), 3),
        "max_altitude_km": round(max(altitudes), 3),
        "final_sma_km": round(1 / (2 / r - v * v / MU), 3),
    }
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")


def advance(state, seconds, dt):
    steps = math.ceil(seconds / dt - 1e-9) if seconds > 0 else 0
    if steps == 0:
        return state
    h = seconds / steps
    for _ in range(steps):
        k1 = derivative(state)
        k2 = derivative(add(state, k1, h / 2))
        k3 = derivative(add(state, k2, h / 2))
        k4 = derivative(add(state, k3, h))
        state = [s + h / 6 * (a + 2 * b + 2 * c + d) for s, a, b, c, d in zip(state, k1, k2, k3, k4)]
    return state


def add(state, rate, h):
    return [s + h * k for s, k in zip(state, rate)]


def derivative(state):
    x, y, z, vx, vy, vz = state
    r2 = x * x + y * y + z * z
    r = math.sqrt(r2)
    central = -MU / (r2 * r)
    factor = 1.5 * J2 * MU * RADIUS ** 2 / r ** 5
    ratio = 5 * z * z / r2
    return [
        vx, vy, vz,
        central * x + factor * x * (ratio - 1),
        central * y + factor * y * (ratio - 1),
        central * z + factor * z * (ratio - 3),
    ]


def burned(state, burn):
    r, v = state[:3], state[3:]
    dv = [burn.get("radial", 0.0) / 1000, burn.get("along_track", 0.0) / 1000, burn.get("cross_track", 0.0) / 1000]
    return r + [w + d for w, d in zip(v, dv)]


def rtn(state, burn):
    r, v = state[:3], state[3:]
    radial = scaled(r, 1 / norm(r))
    normal = cross(r, v)
    normal = scaled(normal, 1 / norm(normal))
    along = cross(normal, radial)
    dv = [
        (burn.get("radial", 0.0) * a + burn.get("along_track", 0.0) * b + burn.get("cross_track", 0.0) * c) / 1000
        for a, b, c in zip(radial, along, normal)
    ]
    return r + [w + d for w, d in zip(v, dv)]


def norm(u):
    return math.sqrt(sum(c * c for c in u))


def scaled(u, k):
    return [c * k for c in u]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
