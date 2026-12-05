# Ephemeris generator: specification

Owner: Flight Dynamics. Status: approved for PATHFINDER-2 operations.

## 1. Purpose

Ground stations point their antennas from a predicted ephemeris: where the
satellite will be, every ten minutes, over the next day. The ephemeris is
generated from the last orbit determination (the state in `mission.json`)
and the maneuvers planned for the day. Stations need the predicted position
to within **50 m** at every sample over the 24 hours: a larger error makes
the narrow-beam X-band antennas miss the pass.

The current `orbit/propagate.py` is a placeholder written for a demo. It is
not used in operations. This document is what the operational generator
must do.

    python3 -m orbit propagate mission.json

writes `out/ephemeris.csv` and `out/summary.json`.

## 2. Units and constants

All positions are in kilometres and all velocities in kilometres per second,
in the Earth-centred inertial frame given in `mission.json` (`ECI J2000`).
Time is seconds from the mission's epoch.

| Constant | Value | Meaning |
|---|---|---|
| μ | 398600.4418 km³/s² | Earth's gravitational parameter (EGM-96) |
| R | 6378.137 km | Earth's equatorial radius (WGS-84) |
| J2 | 1.08262668e-3 | Earth's oblateness coefficient |

The placeholder's μ of 398600 is a rounded value from the demo; at this
altitude it alone moves the satellite by kilometres in a day.

## 3. Force model

The acceleration is two-body gravity plus the J2 term of Earth's
oblateness. Drag, solar radiation pressure and third bodies are below the
50 m budget over one day for this satellite and are left out.

With r = (x, y, z) and r = |r|:

    a = -μ r / r³ + a_J2

    a_J2 = (3/2) J2 μ R² / r⁵ · ( x (5 z²/r² - 1),
                                  y (5 z²/r² - 1),
                                  z (5 z²/r² - 3) )

Note the sign: with this form, a_J2 is added to the two-body term as
written. The z component has 3 where x and y have 1.

## 4. Integration

Any integrator that keeps the position error under 1 m over a day is
acceptable. A fixed-step fourth-order Runge-Kutta at 10 s meets that for
this orbit; the placeholder's first-order step does not, at any step size
that runs in reasonable time.

Samples are taken at exactly `0, step_s, 2·step_s, …, span_s`, both ends
included, so the file has `span_s / step_s + 1` rows. A sample is the state
at that instant: the integrator must land on each sample time, not take the
nearest step.

## 5. Maneuvers

Each maneuver in `mission.json` is an impulsive burn: the velocity changes
instantly by the given amount at `at_s` seconds, and the position does not.
A maneuver at the same time as a sample is applied before that sample is
taken, so the sample shows the state after the burn.

`delta_v_m_s` is given **in metres per second, in the satellite's local
orbital frame (RTN)** at the moment of the burn, not in ECI:

- **radial** (R): along the position vector, away from Earth: r̂ = r / |r|
- **cross_track** (N): along the orbit normal: n̂ = (r × v) / |r × v|
- **along_track** (T): completing the right-handed frame: t̂ = n̂ × r̂

The ECI velocity change is `Δv = (radial · r̂ + along_track · t̂ +
cross_track · n̂) / 1000` in km/s, with r and v taken just before the burn.

## 6. Output

### 6.1 `out/ephemeris.csv`

A header and one row per sample:

    t_s,x_km,y_km,z_km,vx_km_s,vy_km_s,vz_km_s

`t_s` as an integer, positions with 6 decimals (millimetres), velocities
with 9 decimals.

### 6.2 `out/summary.json`

What the mission planner reads:

| Field | Meaning |
|---|---|
| `satellite` | From `mission.json` |
| `samples` | Rows in the ephemeris |
| `min_altitude_km` | Lowest altitude over the samples, above the equatorial radius R, 3 decimals |
| `max_altitude_km` | Highest, likewise |
| `final_sma_km` | Osculating semi-major axis of the last sample, `1 / (2/r - v²/μ)`, 3 decimals |

Altitude here is |r| - R; it is a spherical altitude, as the planner's
tools expect, not a geodetic one.

## 7. Validation

Flight Dynamics validates the generator against its reference propagator
before each mission phase. The tolerance is the 50 m of section 1 at every
sample, and 10 m on `final_sma_km`. `tools/check.py` in this repository is
only a format check for the demo: it does not check accuracy.
