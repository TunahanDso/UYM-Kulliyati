#!/usr/bin/env python3
"""Reproduce the two-axis coupling experiment with standard-library RK4."""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
CASES = ("local", "static", "dynamic", "mismatch")


def simulate(case, dt):
    dynamic = case in ("dynamic", "mismatch")
    kc = 3. if case == "mismatch" else 2.
    state = (0., 0., 0., 0.)
    def force(x):
        q1, q2, v1, v2 = x
        if dynamic:
            return (9-5*q1-2*q2-3*v1, -2*q1-5*q2-3*v2)
        return (10-6*q1-3*v1, (-2 if case == "static" else 0)-6*q2-3*v2)
    def deriv(x):
        q1, q2, v1, v2 = x
        u1, u2 = force(x)
        return (v1, v2, u1-3*v1-(2+kc)*q1+kc*q2,
                u2-3*v2-(2+kc)*q2+kc*q1)
    def shift(x, dx, h):
        return tuple(a+h*b for a,b in zip(x,dx))
    rows = []
    steps, stride = round(6/dt), round(.01/dt)
    for i in range(steps+1):
        if i % stride == 0:
            rows.append((i*dt, *state[:2], *force(state)))
        if i == steps:
            break
        a = deriv(state)
        b = deriv(shift(state,a,dt/2))
        c = deriv(shift(state,b,dt/2))
        d = deriv(shift(state,c,dt))
        state = tuple(x+dt*(aa+2*bb+2*cc+dd)/6
                      for x,aa,bb,cc,dd in zip(state,a,b,c,d))
    return rows


def main():
    results = [simulate(case,.001) for case in CASES]
    refined = [simulate(case,.0005) for case in CASES]
    targets = ((25/24,5/24), (1.,0.), (1.,0.), (10/11,1/11))
    for rows, fine, target in zip(results,refined,targets):
        assert len(rows) == len(fine)
        assert max(abs(a-b) for x,y in zip(rows,fine)
                   for a,b in zip(x[1:],y[1:])) < 1e-5
        assert max(abs(a-b) for a,b in zip(rows[-1][1:3],target)) < 5e-5
    assert max(abs(row[2]) for row in results[2]) < 1e-12
    assert max(abs(row[2]) for row in results[1]) > .01
    assert abs(results[2][-1][4]+2) < 1e-5
    OUT.mkdir(parents=True,exist_ok=True)
    path = OUT/"ch15_coupling.csv"
    with path.open("w",newline="",encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["time_s"]+[f"{v}_{case}" for case in CASES
                                    for v in ("q1","q2","u1","u2")])
        for group in zip(*results):
            writer.writerow([group[0][0]]+[v for row in group for v in row[1:]])
    print("Chapter 15: equilibrium, nominal decoupling and refinement checks passed:",path)


if __name__ == "__main__":
    main()
