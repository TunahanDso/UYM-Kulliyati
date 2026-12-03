#!/usr/bin/env python3
"""White acceleration covariance: analytical, discrete and Monte Carlo checks."""
import csv
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
QA, DT, STEPS, N = .04, .1, 10, 20000


def qd(t):
    return QA*t**3/3, QA*t*t/2, QA*t


def advance(p, t):
    a,b,c = p
    x,y,z = qd(t)
    return a+2*t*b+t*t*c+x, b+t*c+y, c+z


def chol(p):
    a,b,c = p
    l11 = math.sqrt(a)
    l21 = b/l11
    return l11,l21,math.sqrt(c-l21*l21)


def covariance(samples):
    n=len(samples)
    mq=sum(q for q,v in samples)/n
    mv=sum(v for q,v in samples)/n
    return (sum((q-mq)**2 for q,v in samples)/(n-1),
            sum((q-mq)*(v-mv) for q,v in samples)/(n-1),
            sum((v-mv)**2 for q,v in samples)/(n-1))


def write(name,header,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as file:
        w=csv.writer(file)
        w.writerow(header)
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    rng=random.Random(1903)
    samples=[(0.,0.)]*N
    p=(0.,0.,0.)
    l11,l21,l22=chol(qd(DT))
    rows=[(0.,0.,0.,0.,0.,0.,0.)]
    for i in range(1,STEPS+1):
        updated=[]
        for q,v in samples:
            z1,z2=rng.gauss(0,1),rng.gauss(0,1)
            updated.append((q+DT*v+l11*z1,v+l21*z1+l22*z2))
        samples=updated
        p=advance(p,DT)
        exact=qd(i*DT)
        assert max(abs(a-b) for a,b in zip(p,exact))<1e-12
        mc=covariance(samples)
        scales=(p[0],math.sqrt(p[0]*p[2]),p[2])
        assert max(abs(a-b)/s for a,b,s in zip(mc,p,scales))<.05
        rows.append((i*DT,math.sqrt(p[0]),math.sqrt(mc[0]),
                     math.sqrt(p[2]),math.sqrt(mc[2]),p[1],mc[1]))
    p_half=(0.,0.,0.)
    for _ in range(2*STEPS):
        p_half=advance(p_half,DT/2)
    assert max(abs(a-b) for a,b in zip(p_half,p))<1e-12
    l11,l21,l22=chol(p)
    def distance(q,v):
        z1=q/l11
        z2=(v-l21*z1)/l22
        return z1*z1+z2*z2
    c95=-2*math.log(.05)
    coverage=sum(distance(q,v)<=c95 for q,v in samples)/N
    assert .94<coverage<.96
    radius=math.sqrt(c95)
    ellipse=[(l11*radius*math.cos(t),radius*(l21*math.cos(t)+l22*math.sin(t)))
             for t in (2*math.pi*i/180 for i in range(181))]
    write("ch19_covariance.csv",("time_s","sigma_q","mc_sigma_q","sigma_v","mc_sigma_v","cov_qv","mc_cov_qv"),rows)
    write("ch19_samples.csv",("q_error","v_error"),samples[:500])
    write("ch19_ellipse.csv",("q_error","v_error"),ellipse)
    print("Chapter 19: exact and discrete covariance, half step and Monte Carlo passed",
          "P =",p,"sample covariance =",covariance(samples),"coverage =",coverage)


if __name__ == "__main__":
    main()
