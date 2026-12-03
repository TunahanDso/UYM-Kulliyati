#!/usr/bin/env python3
"""Reproduce chapter 14 tracking data and assert analytical equilibria."""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
DESIGNS = ((30., 5., 0., 32.), (46., 7., 64., 0.), (46., 7., 64., 48.))


def simulate(dt, gains):
    kq, kv, ki, nr = gains
    state = (0., 0., 0.)
    steps = round(12 / dt)
    stride = round(.01 / dt)
    switch = round(2 / dt)
    rows = []
    def force(x):
        q, v, z = x
        return -kq*q - kv*v + ki*z + nr
    def deriv(x, d):
        q, v, z = x
        return (v, force(x) + d - 3*v - 2*q, 1-q)
    def shift(x, dx, h):
        return tuple(a+h*b for a,b in zip(x,dx))
    for i in range(steps+1):
        d = -4. if i >= switch else 0.
        if i % stride == 0:
            rows.append((i*dt, state[0], force(state), state[2]))
        if i == steps:
            break
        a = deriv(state,d)
        b = deriv(shift(state,a,dt/2),d)
        c = deriv(shift(state,b,dt/2),d)
        e = deriv(shift(state,c,dt),d)
        state = tuple(x+dt*(aa+2*bb+2*cc+ee)/6
                      for x,aa,bb,cc,ee in zip(state,a,b,c,e))
    return rows


def main():
    assert (3+7, 2+46, 64) == (10, 48, 64)
    datasets = [simulate(.001, g) for g in DESIGNS]
    refined = [simulate(.0005, g) for g in DESIGNS]
    for a,b in zip(datasets,refined):
        assert len(a) == len(b)
        assert max(abs(x[1]-y[1]) for x,y in zip(a,b)) < 1e-5
        assert max(abs(x[2]-y[2]) for x,y in zip(a,b)) < 1e-4
    for rows, expected_q, expected_u in zip(datasets, (.875,1.,1.), (5.75,6.,6.)):
        assert abs(rows[-1][1]-expected_q) < 1e-6
        assert abs(rows[-1][2]-expected_u) < 1e-5
    assert abs(datasets[2][-1][3]-.0625) < 1e-6
    assert datasets[2][0][2] == 48.
    OUT.mkdir(parents=True,exist_ok=True)
    path=OUT/"ch14_tracking.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer=csv.writer(file)
        writer.writerow(("time_s","q_pref","u_pref","q_int","u_int","q_both","u_both"))
        for a,b,c in zip(*datasets):
            writer.writerow([a[0],a[1],a[2],b[1],b[2],c[1],c[2]])
    print("Chapter 14: equilibrium, gain and integration checks passed:", path)


if __name__ == "__main__":
    main()
