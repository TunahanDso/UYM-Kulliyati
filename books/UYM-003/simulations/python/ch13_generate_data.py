#!/usr/bin/env python3
"""Generate deterministic state-feedback comparison data for UYM-003 Chapter 13."""
from __future__ import annotations

import csv
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
OUT.mkdir(parents=True, exist_ok=True)

DT = 0.0005
T_END = 4.0
U_LIMIT = 35.0


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def run(k1: float, k2: float, nbar: float, saturate: bool = False):
    """Simulate xdd + 3 xd + 2 x = u with x=[position, velocity]."""
    x = 0.0
    v = 0.0
    rows = []
    steps = int(T_END / DT) + 1
    for idx in range(steps):
        t = idx * DT
        r = 1.0
        u_cmd = -k1 * x - k2 * v + nbar * r
        u = clamp(u_cmd, -U_LIMIT, U_LIMIT) if saturate else u_cmd
        a = -2.0 * x - 3.0 * v + u
        rows.append((t, x, v, u, u_cmd))
        # Deterministic semi-implicit integration; stable for the selected step.
        v += DT * a
        x += DT * v
    return rows


natural = run(0.0, 0.0, 2.0, False)
moderate = run(30.0, 5.0, 32.0, False)       # desired poles: -4 +/- j4
aggressive = run(98.0, 17.0, 100.0, False)  # desired poles: -10 double
aggressive_sat = run(98.0, 17.0, 100.0, True)

path = OUT / "ch13_state_feedback_comparison.csv"
with path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "time_s",
        "x_natural", "u_natural",
        "x_moderate", "u_moderate",
        "x_aggressive", "u_aggressive",
        "x_aggressive_sat", "u_aggressive_sat", "u_aggressive_cmd",
    ])
    for a, b, c, d in zip(
        natural[::10], moderate[::10], aggressive[::10], aggressive_sat[::10]
    ):
        writer.writerow([
            a[0], a[1], a[3],
            b[1], b[3],
            c[1], c[3],
            d[1], d[3], d[4],
        ])

print(path)
