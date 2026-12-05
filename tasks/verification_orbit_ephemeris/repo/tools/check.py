import csv
import math
import sys

EARTH_RADIUS = 6378.137


def main(path="out/ephemeris.csv"):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("no rows")
    times = [float(row["t_s"]) for row in rows]
    if times[0] != 0 or any(b - a != 600 for a, b in zip(times, times[1:])):
        sys.exit("samples must be every 600 s from 0")
    for row in rows:
        altitude = math.sqrt(sum(float(row[k]) ** 2 for k in ("x_km", "y_km", "z_km"))) - EARTH_RADIUS
        if not 200 < altitude < 2000:
            sys.exit(f"altitude {altitude:.1f} km at t={row['t_s']} is not a low orbit")
    print(f"ok: {len(rows)} samples, altitudes in range")


if __name__ == "__main__":
    main(*sys.argv[1:])
