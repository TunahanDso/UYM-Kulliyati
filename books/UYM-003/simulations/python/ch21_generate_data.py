#!/usr/bin/env python3
"""Matched/mismatched Kalman consistency and dropout regression."""
import csv
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
T, QA, R, N, STEPS = .1, .04, 4e-6, 10000, 60
Q = (QA*T**3/3, QA*T*T/2, QA*T)
SCALES = (1., .1, 10.)


def predict(p, factor):
    a,b,c=p
    x,y,z=Q
    return a+2*T*b+T*T*c+factor*x,b+T*c+factor*y,c+factor*z


def update(p):
    a,b,c=p
    s=a+R
    k,l=a/s,b/s
    j=((1-k)**2*a+k*k*R,(1-k)*(b-l*a)+k*l*R,
       c-2*l*b+l*l*a+l*l*R)
    assert j[0]>0 and j[0]*j[2]-j[1]*j[1]>0
    return j,k,l,s


def nees(eq,ev,p):
    a,b,c=p
    # Cholesky triangular solve avoids explicitly inverting P.
    x=eq/math.sqrt(a)
    y=(ev-b/math.sqrt(a)*x)/math.sqrt(c-b*b/a)
    return x*x+y*y


def write(name,header,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    rng=random.Random(2103)
    states=[(0.,0.,0.,0.,0.,0.,0.,0.)]*N
    covs=[(0.,0.,0.)]*3
    a,b,c=Q
    l11=math.sqrt(a)
    l21=b/l11
    l22=math.sqrt(c-l21*l21)
    rows=[]
    exceed=0
    for step in range(1,STEPS+1):
        gains=[update(predict(p,f)) for p,f in zip(covs,SCALES)]
        covs=[g[0] for g in gains]
        sums=[[0.,0.,0.] for _ in SCALES]
        updated=[]
        for state in states:
            q,v,*hs=state
            z,w=rng.gauss(0,1),rng.gauss(0,1)
            q+=T*v+l11*z
            v+=l21*z+l22*w
            y=q+rng.gauss(0,math.sqrt(R))
            hnew=[]
            for i,(p,k,l,s) in enumerate(gains):
                hq,hv=hs[2*i:2*i+2]
                hq+=T*hv
                nu=y-hq
                hq+=k*nu
                hv+=l*nu
                eq,ev=q-hq,v-hv
                nis=nu*nu/s
                sums[i][0]+=nis
                sums[i][1]+=nees(eq,ev,p)
                sums[i][2]+=eq*eq
                hnew.extend((hq,hv))
                if i==0 and step==STEPS and nis>6.634897:
                    exceed+=1
            updated.append((q,v,*hnew))
        states=updated
        stats=[(s[0]/N,s[1]/N,math.sqrt(s[2]/N)) for s in sums]
        rows.append((step*T,*[x for group in stats for x in group]))
    # 99% two-sided chi-square quantiles / N, rounded outward.
    # df=10000 and df=20000 respectively.
    matched,low,high=stats
    assert .9639<matched[0]<1.0369
    assert 1.9488<matched[1]<2.0520
    assert low[0]>1.5 and low[1]>3
    assert high[0]<.7 and high[1]<1.5
    assert .006<exceed/N<.014
    normal=drop=(0.,0.,0.)
    dropout=[]
    for i in range(1,STEPS+1):
        normal=update(predict(normal,1))[0]
        drop=predict(drop,1)
        if not 21<=i<=30:
            drop=update(drop)[0]
        dropout.append((i*T,math.sqrt(normal[0]),math.sqrt(drop[0])))
    assert dropout[29][2]>.1
    assert dropout[30][2]<.002
    assert abs(dropout[-1][1]-dropout[-1][2])<1e-8
    write("ch21_consistency.csv",["time_s"]+[f"{v}_{c}" for c in ("matched","low","high")
                                                 for v in ("nis","nees","rmse_q")],rows)
    write("ch21_dropout.csv",("time_s","sigma_normal","sigma_dropout"),dropout)
    print("Chapter 21: ANIS/ANEES, gating rate and dropout checks passed",
          "matched/low/high:",stats,"gate rate:",exceed/N,"dropout:",dropout[29])


if __name__ == "__main__":
    main()
