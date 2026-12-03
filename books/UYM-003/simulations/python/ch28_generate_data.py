#!/usr/bin/env python3
"""Integrated educational servo: control, estimation, limits and fault injection."""
import csv
import math
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]/"data"
T=.01
A0=math.exp(-T)
B0=A0*A0
A=[[2*A0-B0,A0-B0,(1-2*A0+B0)/2],
   [-2*(A0-B0),2*B0-A0,A0-B0],[0.,0.,1.]]
Q=(1e-9,1e-6,1e-4)
R=1e-6/3


def plant(q,v,u):
    a=2*(q-u/2)+v
    b=-(q-u/2)-v
    return u/2+a*A0+b*B0,-a*A0-2*b*B0


def uncertain(q,v,u,substeps):
    h=T/substeps
    def acc(q,v):
        return (u-3.8*v-2.5*q-.15*math.tanh(v/.02))/1.3
    for _ in range(substeps):
        a,b=v,acc(q,v)
        c,d=v+h*b/2,acc(q+h*a/2,v+h*b/2)
        e,f=v+h*d/2,acc(q+h*c/2,v+h*d/2)
        g,j=v+h*f,acc(q+h*e,v+h*f)
        q+=h*(a+2*c+2*e+g)/6
        v+=h*(b+2*d+2*f+j)/6
    return q,v


def transpose(a):
    return list(map(list,zip(*a)))


def mm(a,b):
    return [[sum(x*y for x,y in zip(r,c)) for c in zip(*b)] for r in a]


def covariance_check(p):
    assert all(math.isfinite(x) for r in p for x in r)
    assert max(abs(p[i][j]-p[j][i]) for i in range(3) for j in range(3))<1e-12
    # Cholesky factorization checks positive definiteness.
    l=[[0.]*3 for _ in range(3)]
    for i in range(3):
        for j in range(i+1):
            v=p[i][j]-sum(l[i][k]*l[j][k] for k in range(j))
            if i==j:
                assert v>0
                l[i][j]=math.sqrt(v)
            else:
                l[i][j]=v/l[j][j]


def simulate(mode,scenario,substeps=4):
    q=v=hq=hv=hd=integ=u=r=0.
    latched=False
    seed=2803
    p=[[1e-6,0.,0.],[0.,.01,0.],[0.,0.,.25]]
    rows=[]
    for i in range(1201):
        d=-1. if i>=200 else 0.
        if scenario=="stress":
            r=4. if i<500 else .5
        else:
            r=min(.5,r+.005)
        if i:
            hq,hv=plant(hq,hv,u+hd)
            if mode=="kalman":
                p=mm(mm(A,p),transpose(A))
                for j in range(3):
                    p[j][j]+=Q[j]
        seed=(1664525*seed+1013904223)&0xffffffff
        y=q+(((seed+.5)/4294967296-.5)*.002 if scenario=="noise" else 0.)
        if scenario=="fault" and i==400:
            latched=True
        if not latched:
            gain=[.09,.18,.6]
            if mode=="kalman":
                gain=[row[0]/(p[0][0]+R) for row in p]
                m=[[float(j==k)-(gain[j] if k==0 else 0.) for k in range(3)] for j in range(3)]
                p=mm(mm(m,p),transpose(m))
                p=[[p[j][k]+R*gain[j]*gain[k] for k in range(3)] for j in range(3)]
                covariance_check(p)
            e=y-hq
            hq+=gain[0]*e
            hv+=gain[1]*e
            hd+=gain[2]*e
        if mode=="classic":
            uc=12*(r-hq)-4*hv+integ
        elif mode=="lqr":
            uc=4*r-2*hq-hv-hd
        else:
            uc=-46*hq-7*hv+integ-hd
        u=0. if latched else max(-6.,min(6.,uc))
        if latched:
            integ=0.
        elif mode!="lqr":
            integ+=T*((16 if mode=="classic" else 64)*(r-hq)+(u-uc)/.2)
        row=(i*T,r,q,v,hq,hv,hd,d,u,uc,int(latched))
        assert all(math.isfinite(x) for x in row) and abs(u)<=6
        rows.append(row)
        if i<1200:
            q,v=uncertain(q,v,u+d,substeps) if scenario=="uncertain" else plant(q,v,u+d)
    return rows


def metrics(rows,scenario):
    start=500 if scenario=="stress" else 200
    after=rows[start:]
    last=max((i for i,r in enumerate(after) if abs(r[2]-.5)>.01),default=-1)
    settle=None if last==len(after)-1 else (last+1)*T
    peak=max(abs(r[8]) for r in rows)
    err=abs(rows[-1][2]-.5)
    rms=math.sqrt(sum((r[2]-r[4])**2 for r in rows[800:])/len(rows[800:]))
    return settle,peak,err,rms


def write(name,header,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cases=(("classic","nominal"),("lqr","nominal"),("modern","nominal"),
           ("modern","noise"),("kalman","noise"),("modern","uncertain"),
           ("modern","stress"),("modern","fault"))
    results={}
    summary=[]
    for mode,scenario in cases:
        rows=simulate(mode,scenario)
        assert rows==simulate(mode,scenario)
        s,peak,err,rms=metrics(rows,scenario)
        if scenario!="fault":
            assert err<.002 and s is not None
        else:
            assert all(r[10]==0 for r in rows[:400])
            assert all(r[10]==1 and r[8]==0 for r in rows[400:])
            assert abs(rows[-1][2]+.5)<.001
        if scenario=="nominal" and mode=="modern":
            assert s<2.5 and abs(rows[-1][6]+1)<.001
        if scenario=="stress":
            assert s<3.5 and peak==6.
        if scenario=="uncertain":
            fine=simulate(mode,scenario,8)
            assert abs(fine[-1][2]-rows[-1][2])<1e-6
            assert abs(rows[-1][6]+1)>.1
        results[mode,scenario]=rows
        summary.append((mode,scenario,s,peak,err,rms,rows[-1][6],"PASS"))
    c,l,m=(results[mode,"nominal"] for mode in ("classic","lqr","modern"))
    assert metrics(m,"nominal")[0]<metrics(c,"nominal")[0]
    assert metrics(l,"nominal")[1]<metrics(m,"nominal")[1]
    n,k,h=(results[key] for key in (("modern","noise"),("kalman","noise"),("modern","uncertain")))
    stress,fault=(results["modern",s] for s in ("stress","fault"))
    write("ch28_control.csv",("time_s","ref","q_classic","q_lqr","q_modern"),
          [(a[0],a[1],a[2],b[2],c[2]) for a,b,c in zip(c,l,m)])
    write("ch28_estimation.csv",("time_s","d_true","d_fixed","d_kalman","d_uncertain"),
          [(a[0],a[7],a[6],b[6],c[6]) for a,b,c in zip(n,k,h)])
    write("ch28_stress.csv",("time_s","ref_stress","q_stress","q_fault","u_stress","u_fault"),
          [(a[0],a[1],a[2],b[2],a[8],b[8]) for a,b in zip(stress,fault)])
    write("ch28_acceptance.csv",("control","scenario","settle_s","peak_force","final_error_m",
                                "estimate_rmse_m","final_estimated_load","result"),summary)
    print("Chapter 28: 8 integrated cases, limits, estimator, replay and fault latch passed",summary)


if __name__=="__main__":
    main()
