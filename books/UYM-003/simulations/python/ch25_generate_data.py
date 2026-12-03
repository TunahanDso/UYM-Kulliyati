#!/usr/bin/env python3
"""Friction, backlash, two-mass frequency response and digital notch checks."""
import csv
import math
import cmath
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]/"data"
FC,FS,VS,B=1.,1.5,.05,.4
M1,M2,K,C=1.,1.,100.,.6
W0=math.sqrt(K*(1/M1+1/M2))
ZZ,ZP=.03,.3


def friction(v):
    if v==0:
        return 0.,0.,0.  # plotting placeholder, not static friction law
    sign=math.copysign(1,v)
    return B*v,B*v+FC*sign,B*v+(FC+(FS-FC)*math.exp(-(abs(v)/VS)**2))*sign


def play(x,old,h):
    return min(x+h,max(x-h,old))


def response(w,k=K):
    s=1j*w
    den=s*s*(M1*M2*s*s+(M1+M2)*(C*s+k))
    g1=(M2*s*s+C*s+k)/den
    g2=(C*s+k)/den
    gd=1/M1/(s*s+C*(1/M1+1/M2)*s+k*(1/M1+1/M2))
    notch=(s*s+2*ZZ*W0*s+W0**2)/(s*s+2*ZP*W0*s+W0**2)
    assert abs(g1-g2-gd)<1e-10
    return g1,g2,gd,notch


def digital(t):
    gamma=W0/math.tan(W0*t/2)
    def coef(z):
        return (gamma**2+2*z*W0*gamma+W0**2,
                2*(W0**2-gamma**2),gamma**2-2*z*W0*gamma+W0**2)
    a=coef(ZP)
    b=coef(ZZ)
    return tuple(x/a[0] for x in b),tuple(x/a[0] for x in a)


def write(name,head,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    fr=[]
    for i in range(-250,251):
        v=i/1000
        a,b,c=friction(v)
        assert min(a*v,b*v,c*v)>=0
        fr.append((v,a,b,c))
    write("ch25_friction.csv",("velocity","viscous","coulomb","stribeck"),fr)
    h=2.
    xs=[i/10 for i in range(-200,201)]+[i/10 for i in range(199,-201,-1)]+[i/10 for i in range(-199,201)]
    y=xs[0]+h
    rows=[]
    for x in xs:
        y=play(x,y,h)
        assert abs(x-y)<=h+1e-12
        rows.append((x,y))
    assert play(16,18,h)==18 and play(15.9,18,h)==17.9
    write("ch25_backlash.csv",("input_mm","output_mm"),rows)
    g1,g2,gd,n=response(W0)
    assert abs(abs(gd)-1/(1.2*W0))<1e-12
    assert abs(abs(n)-.1)<1e-12
    t=.01
    b,a=digital(t)
    z=cmath.exp(-1j*W0*t)
    hz=sum(v*z**i for i,v in enumerate(b))/sum(v*z**i for i,v in enumerate(a))
    assert abs(abs(hz)-.1)<1e-10
    discriminant=cmath.sqrt(a[1]**2-4*a[2])
    assert max(abs((-a[1]+sign*discriminant)/2) for sign in (-1,1))<1
    def db(x):
        return 20*math.log10(abs(x))
    rows=[]
    for w in sorted(set([10**(-.3+i*2.6/600) for i in range(601)]+[10.,W0])):
        g1,g2,gd,n=response(w)
        rows.append((w,db(g1),db(g2),db(gd),db(gd*n),db(n)))
    write("ch25_frequency.csv",("omega","motor_db","load_db","relative_db","filtered_db","notch_db"),rows)
    shifted=math.sqrt(.8*K*(1/M1+1/M2))
    _,_,gshift,nshift=response(shifted,.8*K)
    print("Chapter 25: friction, play, elastic mode, notch and digital poles passed",
          "frequency",W0,"relative amplitude",1/(1.2*W0),"shifted notch",abs(nshift),
          "shifted relative",abs(gshift),"shifted filtered",abs(gshift*nshift))


if __name__=="__main__":
    main()
