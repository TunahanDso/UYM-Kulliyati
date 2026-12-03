#!/usr/bin/env python3
"""Continuous LQR and scalar DARE regressions, standard library only."""
import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
CASES = {"natural": (0., 0.), "lqr": (2., 1.), "fast": (30., 5.)}


def simulate(gains, dt):
    kq, kv = gains
    state = (1., 0., 0.)
    def deriv(x):
        q, v, j = x
        u = -kq*q-kv*v
        return (v, u-2*q-3*v, 12*q*q+3*v*v+u*u)
    def shift(x, dx, h):
        return tuple(a+h*b for a,b in zip(x,dx))
    rows = []
    steps, stride = round(12/dt), round(.01/dt)
    for i in range(steps+1):
        q,v,j = state
        if i % stride == 0:
            rows.append((i*dt,q,-kq*q-kv*v,j))
        if i == steps:
            break
        a = deriv(state)
        b = deriv(shift(state,a,dt/2))
        c = deriv(shift(state,b,dt/2))
        d = deriv(shift(state,c,dt))
        state = tuple(x+dt*(aa+2*bb+2*cc+dd)/6
                      for x,aa,bb,cc,dd in zip(state,a,b,c,d))
    return rows


def exact_cost(gains):
    # Solve continuous Lyapunov equation for cost from x0=(1,0).
    kq,kv = gains
    a,b = 2+kq,3+kv
    p12 = (12+kq*kq)/(2*a)
    p22 = (3+kv*kv+2*p12)/(2*b)
    return b*p12+a*p22-kq*kv


def main():
    assert -4*2-2**2+12 == 0
    assert 10-3*2-2*1-2*1 == 0
    assert 2*2-6*1-1**2+3 == 0
    results = [simulate(g,.001) for g in CASES.values()]
    fine = [simulate(g,.0005) for g in CASES.values()]
    for g,rows,refined in zip(CASES.values(),results,fine):
        assert len(rows) == len(refined)
        assert max(abs(a-b) for x,y in zip(rows,refined)
                   for a,b in zip(x[1:],y[1:])) < 1e-5
        assert abs(rows[-1][-1]-exact_cost(g)) < 1e-5
    costs = [rows[-1][-1] for rows in results]
    assert abs(costs[1]-10) < 1e-5 and costs[1] < min(costs[0],costs[2])
    p = (1+math.sqrt(41))/2
    k = .1*p/(.1+.01*p)
    lam = 1-.1*k
    assert abs(1-.01*p*p/(.1+.01*p)) < 1e-12
    assert abs(lam) < 1
    assert abs((1+.1*k*k)/(1-lam*lam)-p) < 1e-12
    OUT.mkdir(parents=True,exist_ok=True)
    path = OUT/"ch16_lqr.csv"
    with path.open("w",newline="",encoding="utf-8") as file:
        writer=csv.writer(file)
        writer.writerow(["time_s"]+[f"{v}_{case}" for case in CASES for v in ("q","u","j")])
        for rows in zip(*results):
            writer.writerow([rows[0][0]]+[v for row in rows for v in row[1:]])
    print("Chapter 16: CARE, DARE, Lyapunov cost and refinement checks passed", costs, path)


if __name__ == "__main__":
    main()
