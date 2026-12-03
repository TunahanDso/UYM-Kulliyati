#!/usr/bin/env python3
"""Exact sampled servo and one-sample delay stability regression."""
import csv
import math
import cmath
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]/"data"


def matrices(t):
    a=math.exp(-t)
    b=a*a
    return ((2*a-b,a-b),(-2*(a-b),2*b-a)),((1-2*a+b)/2,a-b)


def det(a):
    if len(a)==2:
        return a[0][0]*a[1][1]-a[0][1]*a[1][0]
    return sum((-1)**j*a[0][j]*det([[row[k] for k in range(3) if k!=j]
                                    for row in a[1:]]) for j in range(3))


def polynomial(m):
    n=len(m)
    tr=sum(m[i][i] for i in range(n))
    if n==2:
        return [1,-tr,det(m)]
    minors=sum(m[i][i]*m[j][j]-m[i][j]*m[j][i]
               for i in range(n) for j in range(i+1,n))
    return [1,-tr,minors,-det(m)]


def roots(p):
    def value(z):
        a=0j
        for c in p:
            a=a*z+c
        return a
    n=len(p)-1
    radius=1+max(abs(c) for c in p[1:])
    zs=[radius*cmath.exp(2j*math.pi*(i+.13)/n) for i in range(n)]
    for _ in range(1000):
        ds=[value(z)/math.prod(z-w for j,w in enumerate(zs) if j!=i)
            for i,z in enumerate(zs)]
        zs=[z-d for z,d in zip(zs,ds)]
        if max(abs(d) for d in ds)<1e-12:
            break
    assert max(abs(value(z)) for z in zs)<1e-8
    return zs


def rho(t):
    a,b=matrices(t)
    direct=[[a[i][j]-b[i]*(30,5)[j] for j in range(2)] for i in range(2)]
    delayed=[[*a[0],b[0]],[*a[1],b[1]],[-30,-5,0]]
    return [max(abs(z) for z in roots(polynomial(m))) for m in (direct,delayed)]


def simulate(t,delay):
    a,b=matrices(t)
    q,v,old=.1,0.,0.
    rows=[]
    for k in range(round(4/t)+1):
        rows.append((k*t,q))
        cmd=-30*q-5*v
        u=old if delay else cmd
        q,v=(a[0][0]*q+a[0][1]*v+b[0]*u,
             a[1][0]*q+a[1][1]*v+b[1]*u)
        old=cmd
    return rows


def main():
    for t,expected in [(0.02,(.9222165102,.9204137797)),
                       (.1,(.6581769400,.8863567780)),
                       (.2,(.4585766647,1.2240800624))]:
        assert max(abs(a-b) for a,b in zip(rho(t),expected))<1e-8
    assert rho(.2)[0]<1<rho(.2)[1]
    d,e=simulate(.2,False),simulate(.2,True)
    assert abs(d[-1][1])<1e-5 and max(abs(q) for _,q in e)>1
    dq=5/4096
    assert abs(dq/.01-.1220703125)<1e-12
    assert abs(dq/(math.sqrt(6)*.01)-.049834996)<1e-6
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"ch24_poles.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(("period_s","rho_direct","rho_delayed"))
        for i in range(10,301,2):
            t=i/1000
            w.writerow((t,*rho(t)))
    with (OUT/"ch24_response.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(("time_s","q_direct","q_delayed"))
        for a,b in zip(d,e):
            w.writerow((*a,b[1]))
    print("Chapter 24: ZOH, spectral radii, delayed instability and quantization passed",rho(.2))


if __name__=="__main__":
    main()
