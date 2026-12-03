#!/usr/bin/env python3
"""Augmented disturbance observer, rank and nonlinear moment regression."""
import csv
import math
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]/"data"


def rank(a,tol=1e-10):
    a=[list(map(float,r)) for r in a]
    row=0
    for col in range(len(a[0])):
        if row==len(a):
            break
        i=max(range(row,len(a)),key=lambda i:abs(a[i][col]))
        if abs(a[i][col])<tol:
            continue
        a[row],a[i]=a[i],a[row]
        p=a[row][col]
        a[row]=[v/p for v in a[row]]
        for j in range(row+1,len(a)):
            v=a[j][col]
            a[j]=[x-v*y for x,y in zip(a[j],a[row])]
        row+=1
    return row


def simulate(dt,aug):
    state=(1.,-.5,0.,0.,0.)
    steps,stride,switch=round(12/dt),round(.01/dt),round(2/dt)
    rows=[]
    def force(x):
        return -2*x[2]-x[3]-(x[4] if aug else 0)
    def deriv(x,d):
        q,v,hq,hv,hd=x
        u=force(x)
        e=q-hq
        return (v,u+d-2*q-3*v,hv+(9 if aug else 10)*e,
                -2*hq-3*hv+u+(hd if aug else 0)+(18 if aug else 10)*e,
                60*e if aug else 0.)
    def shift(x,k,h):
        return tuple(a+h*b for a,b in zip(x,k))
    for i in range(steps+1):
        d=float(i>=switch)
        if i%stride==0:
            rows.append((i*dt,state[0],force(state),state[4],d))
        if i==steps:
            break
        a=deriv(state,d)
        b=deriv(shift(state,a,dt/2),d)
        c=deriv(shift(state,b,dt/2),d)
        e=deriv(shift(state,c,dt),d)
        state=tuple(x+dt*(aa+2*bb+2*cc+ee)/6
                    for x,aa,bb,cc,ee in zip(state,a,b,c,e))
    return rows


def main():
    assert rank([[1,0,0],[0,1,0],[-2,-3,1]])==3
    assert rank([[1,0,1],[0,1,0],[-2,-3,0]])==3
    assert rank([[1,0,0,1],[0,1,0,0],[-2,-3,1,0],[6,7,-3,0]])==3
    assert (3+9,3*9+2+18,60)==(12,47,60)
    coarse=[simulate(.001,a) for a in (False,True)]
    fine=[simulate(.0005,a) for a in (False,True)]
    for a,b in zip(coarse,fine):
        assert len(a)==len(b)
        assert max(abs(x-y) for u,v in zip(a,b)
                   for x,y in zip(u[1:],v[1:]))<1e-6
    base,aug=coarse
    assert abs(base[-1][1]-9/28)<1e-6
    assert abs(aug[-1][1])<1e-6 and abs(aug[-1][2]+1)<1e-6
    assert abs(aug[-1][3]-1)<1e-8
    h=.6
    s=h*h*.25+.04
    k=.25*h/s
    assert abs(k-15/13)<1e-12
    assert abs((1-k*h)**2*.25+k*k*.04-1/13)<1e-12
    points=[1.,1.5,.5]
    wm=[0.,.5,.5]
    wc=[2.,.5,.5]
    y=[x*x for x in points]
    mu=sum(w*v for w,v in zip(wm,y))
    var=sum(w*(v-mu)**2 for w,v in zip(wc,y))
    cross=sum(w*(x-1)*(v-mu) for w,x,v in zip(wc,points,y))
    assert abs(mu-1.25)<1e-12 and abs(var-1.125)<1e-12 and abs(cross-.5)<1e-12
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"ch22_load.csv").open("w",newline="",encoding="utf-8") as file:
        writer=csv.writer(file)
        writer.writerow(("time_s","q_base","u_base","q_aug","u_aug","d_est","d_true"))
        for a,b in zip(base,aug):
            writer.writerow((a[0],a[1],a[2],b[1],b[2],b[3],b[4]))
    print("Chapter 22: ranks, observer equilibrium, refinement, EKF and UKF moments passed",
          "base:",base[-1],"augmented:",aug[-1])


if __name__=="__main__":
    main()
