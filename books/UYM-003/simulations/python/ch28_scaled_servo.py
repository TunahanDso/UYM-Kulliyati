#!/usr/bin/env python3
"""UYM-002 requirements bridge: explicitly assumed rigid 40 kg model."""
import csv
import math
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]/"data"
T=.001
M,B,KP,KD,KI=40.,80.,336000.,5920.,6800000.

def profile(t):
    if t<.12: return 2.5*t*t,5*t,5.
    if t<.5: return .036+.6*(t-.12),.6,0.
    if t<.62:
        h=t-.5
        return .264+.6*h-2.5*h*h,.6-5*h,-5.
    return .3,0.,0.

def simulate(integral,load):
    q=v=integ=0.
    rows=[]
    e=math.exp(-B/M*T)
    for i in range(1501):
        t=i*T
        r,vr,ar=profile(t)
        d=load if i>=200 else 0.
        error=r-q
        uc=M*ar+B*vr+KP*error+KD*(vr-v)+(integ if integral else 0.)
        u=max(-1500.,min(1500.,uc))
        rows.append((t,r,q,v,u))
        if i==1500: break
        vs=(u+d)/B
        q+=vs*T+(v-vs)*(1-e)/(B/M)
        v=vs+(v-vs)*e
        if integral: integ+=T*(KI*error+(u-uc)/.02)
    return rows

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cases=[simulate(False,0.),simulate(True,-100.),simulate(True,-1000.)]
    for rows,expected in zip(cases,(.6000230034971681,.6045302556605512,.6453068063472404)):
        assert abs(max(abs(r[3]) for r in rows)-expected)<1e-9
        assert max(abs(r[4]) for r in rows)<=1500.
        assert max(abs(r[2]-.3) for r in rows[620:])<5e-6
        # Strict speed requirement deliberately FAILS: do not conflate with regression PASS.
        assert max(abs(r[3]) for r in rows)>.6
    assert abs(.3-(.6**2/5+.6*.38))<1e-12
    with (OUT/"ch28_scaled.csv").open("w",newline="",encoding="utf-8") as file:
        w=csv.writer(file)
        w.writerow(("time_s","v_nominal","v_load100","v_load1000"))
        for a,b,c in zip(*cases): w.writerow((a[0],a[3],b[3],c[3]))
    print("Chapter 28 scaled: regression passed; strict physical speed requirement FAIL in all cases")
if __name__=="__main__": main()
