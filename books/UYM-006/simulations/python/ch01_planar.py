"""UYM-006 chapter 1: ideal 2R, no hardware claims."""
import csv
import math
from pathlib import Path
import random

L1, L2 = 0.4, 0.3

def fk(q):
    a, b = q
    return (L1*math.cos(a)+L2*math.cos(a+b),
            L1*math.sin(a)+L2*math.sin(a+b))

def jac(q):
    a,b=q
    return ((-L1*math.sin(a)-L2*math.sin(a+b), -L2*math.sin(a+b)),
            (L1*math.cos(a)+L2*math.cos(a+b), L2*math.cos(a+b)))

def ik(p):
    x,y=p
    if not all(map(math.isfinite,p)):
        raise ValueError("nonfinite target")
    c=(x*x+y*y-L1*L1-L2*L2)/(2*L1*L2)
    if c < -1-1e-12 or c > 1+1e-12:
        raise ValueError("unreachable target")
    c=max(-1.,min(1.,c))
    s=math.sqrt(max(0.,1-c*c))
    out=[]
    for sign in (1,-1):
        b=math.atan2(sign*s,c)
        a=math.atan2(y,x)-math.atan2(L2*math.sin(b),L1+L2*math.cos(b))
        out.append((math.atan2(math.sin(a),math.cos(a)),b))
    return out

def fd(q,h=1e-6):
    cols=[]
    for i in range(2):
        plus=list(q);minus=list(q)
        plus[i]+=h;minus[i]-=h
        p,m=fk(plus),fk(minus)
        cols.append(tuple((a-b)/(2*h) for a,b in zip(p,m)))
    return tuple(zip(*cols))

def det(j):
    return j[0][0]*j[1][1]-j[0][1]*j[1][0]

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def mv(j,v):
    return tuple(dot(row,v) for row in j)

def check():
    for q,p in [((0,0),(.7,0)),((0,math.pi/2),(.4,.3)),((0,math.pi),(.1,0))]:
        assert math.dist(fk(q),p)<1e-12
    for p in [(0,0),(.8,0),(float("nan"),0)]:
        try: ik(p)
        except ValueError: pass
        else: raise AssertionError("invalid target accepted")
    for p in [(.7,0),(.1,0),(.45,.25)]:
        for q in ik(p):
            assert math.dist(fk(q),p)<1e-10
    rng=random.Random(6001)
    max_fd=0.
    for _ in range(1000):
        q=tuple(rng.uniform(-math.pi,math.pi) for _ in range(2))
        j=jac(q)
        max_fd=max(max_fd,max(abs(a-b) for r,s in zip(j,fd(q)) for a,b in zip(r,s)))
        assert abs(det(j)-L1*L2*math.sin(q[1]))<1e-12
        for q2 in ik(fk(q)):
            assert math.dist(fk(q2),fk(q))<1e-10
        v=(.1,-.2);f=(10.,5.)
        tau=mv(tuple(zip(*j)),f)
        assert abs(dot(tau,v)-dot(f,mv(j,v)))<1e-12
    assert max_fd<1e-8
    assert abs(det(jac((0,0))))<1e-12
    assert abs(det(jac((0,math.pi))))<1e-12
    print("PASS: 1000 seeded cases; max FD error",max_fd)
    print("IK branches:",ik((.45,.25)))
    return max_fd

if __name__=="__main__":
    check()
    dest=Path(__file__).resolve().parents[1]/"data"/"ch01_planar.csv"
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("w",newline="") as file:
        writer=csv.writer(file)
        writer.writerow(["q2_deg","det_m2_per_rad2","max_fd_error"])
        for deg in range(-180,181):
            q=(0,math.radians(deg))
            j=jac(q)
            error=max(abs(a-b) for r,s in zip(j,fd(q)) for a,b in zip(r,s))
            writer.writerow([deg,det(j),error])
    print(dest)
