#!/usr/bin/env python3
"""Full/reduced observer-feedback experiments with analytic regression tests."""
import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
CASES = ("full", "zero", "measured", "reduced", "load")


def simulate(case, dt):
    reduced = case == "reduced"
    full = case == "full"
    state = (1., -.5, 1. if case == "measured" else 0., -3. if reduced else 0.)
    steps, stride, switch = round(12/dt), round(.01/dt), round(2/dt)
    def estimate(x):
        q,v,hq,hv = x
        return (q,v) if full else (q,hv+3*q) if reduced else (hq,hv)
    def force(x):
        qh,vh = estimate(x)
        return -2*qh-vh
    def deriv(x,d):
        q,v,hq,hv = x
        u = force(x)
        plant = (v,u+d-3*v-2*q)
        if full:
            return (*plant,0.,0.)
        if reduced:
            return (*plant,0.,-6*hv-20*q+u)
        innovation = q-hq
        return (*plant,hv+10*innovation,-2*hq-3*hv+u+10*innovation)
    def shift(x,dx,h):
        return tuple(a+h*b for a,b in zip(x,dx))
    rows = []
    for i in range(steps+1):
        if i % stride == 0:
            q,v = state[:2]
            qh,vh = estimate(state)
            rows.append((i*dt,q,force(state),qh,q-qh,v-vh))
        if i == steps:
            break
        d = float(case == "load" and i >= switch)
        a = deriv(state,d)
        b = deriv(shift(state,a,dt/2),d)
        c = deriv(shift(state,b,dt/2),d)
        e = deriv(shift(state,c,dt),d)
        state = tuple(x+dt*(aa+2*bb+2*cc+ee)/6
                      for x,aa,bb,cc,ee in zip(state,a,b,c,e))
    return rows


def main():
    assert 3+10 == 13 and 3*10+2+10 == 42
    results = [simulate(c,.001) for c in CASES]
    fine = [simulate(c,.0005) for c in CASES]
    for rows,ref in zip(results,fine):
        assert len(rows)==len(ref)
        assert max(abs(a-b) for x,y in zip(rows,ref)
                   for a,b in zip(x[1:],y[1:]))<1e-6
    for rows in results[:-1]:
        assert max(abs(rows[-1][i]) for i in (1,2,4,5))<1e-6
    assert results[0][0][2] == -1.5
    assert results[1][0][2] == 0.
    assert results[2][0][2] == -2.
    assert max(abs(row[5]+.5*math.exp(-6*row[0]))
               for row in results[3])<1e-8
    last = results[-1][-1]
    assert abs(last[1]-9/28)<1e-6
    assert abs(last[4]-1/42)<1e-8 and abs(last[5]-10/42)<1e-8
    OUT.mkdir(parents=True,exist_ok=True)
    path = OUT/"ch18_feedback.csv"
    with path.open("w",newline="",encoding="utf-8") as file:
        writer=csv.writer(file)
        writer.writerow(["time_s"]+[f"{v}_{c}" for c in CASES
                                    for v in ("q","u","qhat","eq","ev")])
        for rows in zip(*results):
            writer.writerow([rows[0][0]]+[v for row in rows for v in row[1:]])
    print("Chapter 18: observer poles, initial input, reduced error, loaded equilibrium and refinement passed")


if __name__ == "__main__":
    main()
