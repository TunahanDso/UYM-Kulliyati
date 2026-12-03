#!/usr/bin/env python3
"""Deterministic window reconstruction and observer error checks."""
import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"


def coefficients(t):
    a = math.exp(-t)
    # expm1 avoids cancellation for very short intervals.
    return a*(2-a), -a*math.expm1(-t)


def simulate(dt, corrected):
    a, c = (7., 8.) if corrected else (0., 2.)
    b = 3.
    x = (1., -.5)
    steps, stride, switch = round(12/dt), round(.01/dt), round(2/dt)
    rows = []
    def deriv(z, d):
        q,v = z
        return (v-a*q, d-c*q-b*v)
    def shift(z,k,h):
        return tuple(x+h*y for x,y in zip(z,k))
    for i in range(steps+1):
        if i % stride == 0:
            rows.append((i*dt,*x))
        if i == steps:
            break
        d = float(i >= switch)
        k1 = deriv(x,d)
        k2 = deriv(shift(x,k1,dt/2),d)
        k3 = deriv(shift(x,k2,dt/2),d)
        k4 = deriv(shift(x,k3,dt),d)
        x = tuple(v+dt*(a+2*b+2*c+d)/6
                  for v,a,b,c,d in zip(x,k1,k2,k3,k4))
    return rows


def main():
    alpha,beta = coefficients(math.log(2))
    assert abs(alpha-.75)<1e-12 and abs(beta-.25)<1e-12
    assert abs((.625-alpha)/beta+.5)<1e-12
    assert abs(.001*(1+alpha)/beta-.007)<1e-12
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT/"ch17_window.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(("interval_s","velocity_bound"))
        for i in range(401):
            t=10**(-2+i*math.log10(600)/400)
            a,b=coefficients(t)
            w.writerow((t,.001*(1+a)/b))
    results = [simulate(.001,c) for c in (False,True)]
    fine = [simulate(.0005,c) for c in (False,True)]
    for rows,ref,target in zip(results,fine,((.5,0),(1/29,7/29))):
        assert len(rows)==len(ref)
        assert max(abs(a-b) for x,y in zip(rows,ref)
                   for a,b in zip(x[1:],y[1:]))<1e-6
        assert max(abs(a-b) for a,b in zip(rows[-1][1:],target))<1e-4
    with (OUT/"ch17_observer.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(("time_s","e_q_open","e_v_open","e_q_corrected","e_v_corrected"))
        for a,b in zip(*results):
            w.writerow((*a,*b[1:]))
    print("Chapter 17: reconstruction, noise bound, error equilibria and refinement passed")


if __name__ == "__main__":
    main()
