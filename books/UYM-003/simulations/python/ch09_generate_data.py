#!/usr/bin/env python3
"""Generate deterministic Chapter 9 loop-shaping and time-response data without third-party packages."""
from __future__ import annotations
from cmath import phase
from math import log10, pi, sin, sqrt
from pathlib import Path
import csv

OUT = Path(__file__).resolve().parents[1] / "data"
OUT.mkdir(parents=True, exist_ok=True)


def polymul(a, b):
    out = [0.0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            out[i + j] += ai * bj
    return out


def polyadd(a, b):
    n = max(len(a), len(b))
    out = [0.0] * n
    for i, v in enumerate(a):
        out[i] += v
    for i, v in enumerate(b):
        out[i] += v
    return out


def polyval_asc(coeffs, s):
    acc = 0j
    for c in reversed(coeffs):
        acc = acc * s + c
    return acc


def tf_eval(num, den, w):
    s = 1j * w
    return polyval_asc(num, s) / polyval_asc(den, s)


def logspace(a, b, n):
    return [10 ** (a + (b - a) * i / (n - 1)) for i in range(n)]


def db(x):
    return 20.0 * log10(max(abs(x), 1e-15))


def closed_loop(loop_num, loop_den):
    return loop_num[:], polyadd(loop_den, loop_num)


def series(num1, den1, num2, den2):
    return polymul(num1, num2), polymul(den1, den2)


def canonical(num, den):
    lead = den[-1]
    den = [v / lead for v in den]
    num = [v / lead for v in num]
    n = len(den) - 1
    num = num + [0.0] * (n - len(num))
    return den[:-1], num[:n]


def simulate_step(num, den, t_end=5.0, dt=0.0005, sample_dt=0.005):
    a, c = canonical(num, den)
    n = len(a)
    x = [0.0] * n
    rows = []
    sample_every = max(1, round(sample_dt / dt))

    def f(state):
        dx = [0.0] * n
        for i in range(n - 1):
            dx[i] = state[i + 1]
        dx[-1] = 1.0 - sum(a[i] * state[i] for i in range(n))
        return dx

    def add_scaled(v, k, scale):
        return [v[i] + scale * k[i] for i in range(n)]

    steps = round(t_end / dt)
    for k in range(steps + 1):
        if k % sample_every == 0:
            y = sum(c[i] * x[i] for i in range(n))
            rows.append((k * dt, y))
        k1 = f(x)
        k2 = f(add_scaled(x, k1, dt / 2))
        k3 = f(add_scaled(x, k2, dt / 2))
        k4 = f(add_scaled(x, k3, dt))
        x = [x[i] + dt * (k1[i] + 2*k2[i] + 2*k3[i] + k4[i]) / 6 for i in range(n)]
    return rows


# P(s)=1/[s(1+s/5)(1+s/50)] = 250/[s(s+5)(s+50)]
P_num = [250.0]
P_den = polymul([0.0, 1.0], polymul([5.0, 1.0], [50.0, 1.0]))

K0 = 5.139
C0_num, C0_den = [K0], [1.0]

phi = 32.0 * pi / 180.0
alpha = (1.0 + sin(phi)) / (1.0 - sin(phi))
wc = 6.0
wz = wc / sqrt(alpha)
wp = wc * sqrt(alpha)
P_wc = tf_eval(P_num, P_den, wc)
Kc = 1.0 / (abs(P_wc) * sqrt(alpha))
Clead_num = [Kc, Kc / wz]
Clead_den = [1.0, 1.0 / wp]

# Fivefold low-frequency boost, approximately unity near crossover.
Clag_num = [5.0, 5.0 / 0.3]
Clag_den = [1.0, 1.0 / 0.06]

# Notch centered at 80 rad/s.
wn, zz, zp = 80.0, 0.05, 0.35
Cnotch_num = [wn*wn, 2.0*zz*wn, 1.0]
Cnotch_den = [wn*wn, 2.0*zp*wn, 1.0]

Cfull_num, Cfull_den = series(Clead_num, Clead_den, Clag_num, Clag_den)
Cfull_num, Cfull_den = series(Cfull_num, Cfull_den, Cnotch_num, Cnotch_den)

L0_num, L0_den = series(P_num, P_den, C0_num, C0_den)
Llead_num, Llead_den = series(P_num, P_den, Clead_num, Clead_den)
Lfull_num, Lfull_den = series(P_num, P_den, Cfull_num, Cfull_den)

with (OUT / "ch09_frequency_data.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["omega", "original_mag_db", "original_phase_deg", "lead_mag_db", "lead_phase_deg", "full_mag_db", "full_phase_deg", "notch_mag_db", "notch_phase_deg"])
    for w in logspace(-2, 3, 520):
        vals = [tf_eval(L0_num, L0_den, w), tf_eval(Llead_num, Llead_den, w), tf_eval(Lfull_num, Lfull_den, w), tf_eval(Cnotch_num, Cnotch_den, w)]
        phases = [phase(v) * 180 / pi for v in vals[:3]]
        phases = [p - 360 if p > 0 else p for p in phases]
        writer.writerow([w, db(vals[0]), phases[0], db(vals[1]), phases[1], db(vals[2]), phases[2], db(vals[3]), phase(vals[3]) * 180 / pi])

T0_num, T0_den = closed_loop(L0_num, L0_den)
Tlead_num, Tlead_den = closed_loop(Llead_num, Llead_den)
Tfull_num, Tfull_den = closed_loop(Lfull_num, Lfull_den)
# Reference prefilter; the lead feedback loop remains unchanged.
Tpref_num, Tpref_den = series(Tlead_num, Tlead_den, [8.0], [8.0, 1.0])
# Plant-input load disturbance P/(1+P*Clead); prefilter is absent from this channel.
D_num = polymul(P_num, Clead_den)
D_den = polyadd(polymul(P_den, Clead_den), polymul(P_num, Clead_num))

responses = [
    simulate_step(T0_num, T0_den),
    simulate_step(Tlead_num, Tlead_den),
    simulate_step(Tfull_num, Tfull_den),
    simulate_step(Tpref_num, Tpref_den),
    simulate_step(D_num, D_den),
]
with (OUT / "ch09_step_data.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["time", "original", "lead", "full", "prefiltered", "load_disturbance"])
    for rows in zip(*responses):
        writer.writerow([rows[0][0]] + [r[1] for r in rows])

print(f"alpha={alpha:.6f}, wz={wz:.6f}, wp={wp:.6f}, Kc={Kc:.6f}")
