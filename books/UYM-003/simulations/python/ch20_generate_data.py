#!/usr/bin/env python3
"""Matched linear Gaussian Kalman experiment and covariance regression."""
import csv
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
T, QA, R, N, STEPS = .1, .04, 4e-6, 20000, 50
Q = (QA*T**3/3, QA*T*T/2, QA*T)


def predict(p):
    a,b,c=p
    x,y,z=Q
    return a+2*T*b+T*T*c+x,b+T*c+y,c+z


def update(p):
    a,b,c=p
    s=a+R
    k,l=a/s,b/s
    j=(1-k)**2*a+k*k*R, (1-k)*(b-l*a)+k*l*R, c-2*l*b+l*l*a+l*l*R
    short=(a-k*a,b-k*b,c-l*b)
    assert max(abs(x-y) for x,y in zip(j,short))<1e-12
    assert j[0]>=0 and j[2]>=0 and j[0]*j[2]-j[1]**2>=-1e-15
    return (k,l),j


def write(name,header,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    rng=random.Random(2003)
    states=[(0.,0.,0.,0.)]*N
    a,b,c=Q
    l11=math.sqrt(a)
    l21=b/l11
    l22=math.sqrt(c-l21*l21)
    p=(0.,0.,0.)
    rows=[]
    trace=[]
    for step in range(1,STEPS+1):
        gain,p=update(predict(p))
        k,l=gain
        if step==1:
            assert abs(k-10/13)<1e-12 and abs(l-150/13)<1e-12
            assert abs(p[2]-0.0016923076923076923)<1e-12
        updated=[]
        sq=sv=cross=raw_sq=open_sq=0.
        for i,(q,v,hq,hv) in enumerate(states):
            z,w=rng.gauss(0,1),rng.gauss(0,1)
            q+=T*v+l11*z
            v+=l21*z+l22*w
            y=q+rng.gauss(0,math.sqrt(R))
            hq+=T*hv
            innovation=y-hq
            hq+=k*innovation
            hv+=l*innovation
            eq,ev=q-hq,v-hv
            sq+=eq*eq
            sv+=ev*ev
            cross+=eq*ev
            raw_sq+=(y-q)**2
            open_sq+=q*q
            updated.append((q,v,hq,hv))
            if i==0:
                trace.append((step*T,q,y,hq,v,hv))
        states=updated
        empirical=(sq/N,cross/N,sv/N)
        scales=(p[0],math.sqrt(p[0]*p[2]),p[2])
        assert max(abs(x-y)/z for x,y,z in zip(empirical,p,scales))<.06
        rows.append((step*T,math.sqrt(p[0]),math.sqrt(sq/N),
                     math.sqrt(p[2]),math.sqrt(sv/N),math.sqrt(raw_sq/N),
                     math.sqrt(open_sq/N),k,l))
    assert rows[-1][2]<rows[-1][5]<rows[-1][6]
    write("ch20_statistics.csv",("time_s","sigma_q","rmse_q","sigma_v","rmse_v","sensor_rmse","open_rmse","gain_q","gain_v"),rows)
    write("ch20_trace.csv",("time_s","q_true","measurement","q_est","v_true","v_est"),trace)
    print("Chapter 20: Joseph, first gain, covariance and Monte Carlo checks passed; last row:",rows[-1])


if __name__ == "__main__":
    main()
