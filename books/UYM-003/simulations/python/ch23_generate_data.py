#!/usr/bin/env python3
"""Sampled actuator saturation and anti-windup regression."""
import csv
import math
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]/"data"
MODES=("plain","conditional","backcalc")


def plant(q,v,u,t):
    eq=u/2
    a=2*(q-eq)+v
    b=-(q-eq)-v
    return eq+a*math.exp(-t)+b*math.exp(-2*t), -a*math.exp(-t)-2*b*math.exp(-2*t)


def simulate(t,mode):
    q=v=i_term=0.
    rows=[]
    for k in range(round(15/t)+1):
        r=4. if k<round(5/t) else 1.
        uc=-46*q-7*v+i_term
        ua=max(-6.,min(6.,uc))
        rows.append((k*t,r,q,v,i_term,uc,ua))
        if k==round(15/t):
            break
        g=64*(r-q)
        if mode=="conditional" and ((uc>=6 and g>0) or (uc<=-6 and g<0)):
            g=0.
        if mode=="backcalc":
            g+=(ua-uc)/.2
        q,v=plant(q,v,ua,t)
        i_term+=t*g
    return rows


def metrics(rows,t):
    after=rows[round(5/t):]
    last_out=max((j for j,r in enumerate(after) if abs(r[2]-1)>.02),default=-1)
    assert last_out<len(after)-1
    return (max(abs(r[4]) for r in rows),(last_out+1)*t,
            sum(abs(r[5])>6 for r in after[:-1])*t)


def main():
    for q,v,u in [(1.,-.5,3.),(0.,0.,-6.),(3.,0.,6.)]:
        a=plant(q,v,u,.01)
        b=plant(*plant(q,v,u,.005),u,.005)
        assert max(abs(x-y) for x,y in zip(a,b))<1e-12
    results=[simulate(.01,m) for m in MODES]
    refined=[simulate(.005,m) for m in MODES]
    stats=[metrics(r,.01) for r in results]
    fine=[metrics(r,.005) for r in refined]
    for rows,s,sf in zip(results,stats,fine):
        assert max(abs(r[6]) for r in rows)<=6
        assert abs(rows[-1][2]-1)<1e-4 and abs(rows[-1][6]-2)<1e-4
        assert abs(s[1]-sf[1])<.05
    assert stats[0][0]>600 and stats[1][0]<160 and stats[2][0]<160
    assert stats[0][1]>6 and max(stats[1][1],stats[2][1])<3
    assert stats[0][2]>3.5 and max(stats[1][2],stats[2][2])<.2
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"ch23_windup.csv").open("w",newline="",encoding="utf-8") as file:
        w=csv.writer(file)
        w.writerow(["time_s","reference"]+[f"{v}_{m}" for m in MODES
                                          for v in ("q","v","i","uc","ua")])
        for group in zip(*results):
            w.writerow([*group[0][:2]]+[x for row in group for x in row[2:]])
    print("Chapter 23: exact ZOH, force bounds, settling and sample-rate checks passed",stats)


if __name__=="__main__":
    main()
