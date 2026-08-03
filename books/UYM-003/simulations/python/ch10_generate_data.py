#!/usr/bin/env python3
"""Generate deterministic servo tracking/disturbance data for UYM-003 Chapter 10."""
from __future__ import annotations

import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
OUT.mkdir(parents=True, exist_ok=True)

DT = 0.0005
T_END = 2.5
M_ACT = 2.2
B_ACT = 9.0
M_NOM = 2.0
B_NOM = 8.0
KP = 72.0
KD = 16.0
TAU_Q = 0.04
U_MAX = 150.0
MOVE = 0.1
MOVE_T = 1.0


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def reference(t: float) -> tuple[float, float, float]:
    """Quintic point-to-point trajectory and first two derivatives."""
    if t <= 0.0:
        return 0.0, 0.0, 0.0
    if t >= MOVE_T:
        return MOVE, 0.0, 0.0
    s = t / MOVE_T
    p = 10*s**3 - 15*s**4 + 6*s**5
    pd = (30*s**2 - 60*s**3 + 30*s**4) / MOVE_T
    pdd = (60*s - 180*s**2 + 120*s**3) / (MOVE_T**2)
    return MOVE*p, MOVE*pd, MOVE*pdd


def disturbance(t: float) -> float:
    return 12.0 if 1.25 <= t <= 1.65 else 0.0


def run(mode: str) -> list[tuple[float, ...]]:
    x = 0.0
    v = 0.0
    dhat = 0.0
    rows: list[tuple[float, ...]] = []
    steps = int(T_END / DT) + 1
    for k in range(steps):
        t = k * DT
        r, rd, rdd = reference(t)
        d = disturbance(t)
        u_fb = KP * (r - x) + KD * (rd - v)
        u_ff = M_NOM * rdd + B_NOM * rd if mode in {"ff", "dob"} else 0.0
        u = u_fb + u_ff
        if mode == "dob":
            u -= dhat
        u = clamp(u, -U_MAX, U_MAX)
        a = (u + d - B_ACT * v) / M_ACT
        if mode == "dob":
            residual = M_NOM * a + B_NOM * v - u
            dhat += DT * (residual - dhat) / TAU_Q
        else:
            dhat = 0.0
        rows.append((t, r, rd, rdd, x, v, u, d, dhat, r-x))
        v += DT * a
        x += DT * v
    return rows

fb = run("fb")
ff = run("ff")
dob = run("dob")

path = OUT / "ch10_servo_comparison.csv"
with path.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow([
        "time_s", "reference_m", "reference_velocity_mps", "reference_accel_mps2",
        "x_fb_m", "x_ff_m", "x_dob_m",
        "error_fb_m", "error_ff_m", "error_dob_m",
        "u_fb_N", "u_ff_N", "u_dob_N", "disturbance_N", "dhat_N"
    ])
    for a, b, c in zip(fb[::10], ff[::10], dob[::10]):
        w.writerow([
            a[0], a[1], a[2], a[3],
            a[4], b[4], c[4],
            a[9], b[9], c[9],
            a[6], b[6], c[6], a[7], c[8]
        ])

freq_path = OUT / "ch10_bandwidth_hierarchy.csv"
with freq_path.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["omega", "position_dB", "speed_dB", "current_dB"])
    n = 321
    for i in range(n):
        exponent = -1.0 + 5.0 * i / (n - 1)
        omega = 10.0 ** exponent
        values = []
        for wc in (10.0, 80.0, 800.0):
            mag = 1.0 / math.sqrt(1.0 + (omega / wc) ** 2)
            values.append(20.0 * math.log10(mag))
        w.writerow([omega, *values])


def metrics(rows: list[tuple[float, ...]]) -> tuple[float, float, float]:
    errors = [abs(r[9]) for r in rows]
    tracking = [r[9] for r in rows if 0.0 <= r[0] <= 1.0]
    disturbed = [r[9] for r in rows if 1.25 <= r[0] <= 1.9]
    max_track = max(abs(e) for e in tracking)
    max_dist = max(abs(e) for e in disturbed)
    rms = math.sqrt(sum(e*e for e in errors) / len(errors))
    return max_track, max_dist, rms

for label, rows in (("FB", fb), ("FF", ff), ("FF+DOB", dob)):
    mt, md, rms = metrics(rows)
    print(f"{label}: max_track={1000*mt:.3f} mm, max_dist={1000*md:.3f} mm, rms={1000*rms:.3f} mm")
print(path)
print(freq_path)
