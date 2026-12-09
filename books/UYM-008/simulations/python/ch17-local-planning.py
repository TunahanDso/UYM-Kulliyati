"""Constant relative velocity disks; not a physical safety controller."""
from itertools import product
from math import inf, sqrt, isclose, isfinite

EPS=1e-10

def terms(p,u,R):
    if len(p)!=2 or len(u)!=2 or not all(isfinite(x) for x in (*p,*u,R)) or R<=0:
        raise ValueError("invalid disk model")
    return sum(x*x for x in u),sum(x*y for x,y in zip(p,u)),sum(x*x for x in p)-R*R

def ttc(p,u,R):
    a,b,c=terms(p,u,R)
    if c<=0: return 0.
    disc=b*b-a*c
    if a==0 or b<=0 or disc<0: return inf
    return c/(b+sqrt(disc))

def min_distance2(p,u,H):
    if not isfinite(H) or H<0: raise ValueError("horizon")
    a=sum(x*x for x in u);b=sum(x*y for x,y in zip(p,u))
    t=max(0.,min(H,b/a)) if a else 0.
    return sum((x-t*y)**2 for x,y in zip(p,u))

def collision(p,u,R,H):
    terms(p,u,R)
    return min_distance2(p,u,H)<=R*R+EPS

def select(p,vo,R,H,candidates,pref):
    allowed=[v for v in candidates if not collision(p,tuple(x-y for x,y in zip(v,vo)),R,H)]
    return min(allowed,key=lambda v:sum((x-y)**2 for x,y in zip(v,pref)),default=None)

def stop_distance(v,w,tau,B,R):
    if not all(isfinite(x) for x in (v,w,tau,B,R)) or min(v,w,tau)<0 or min(B,R)<=0:
        raise ValueError("invalid braking parameters")
    return R+(v+w)*tau+v*v/(2*B)+w*v/B

def main():
    checked=hits=0
    for px,py,ux,uy in product(range(-2,3),repeat=4):
        p,u=(px,py),(ux,uy)
        for R,H in product((.5,1.,1.5),(0.,1.,3.)):
            a=collision(p,u,R,H)
            b=ttc(p,u,R)<=H+EPS
            assert a==b,(p,u,R,H)
            hits+=a;checked+=1
    assert checked==5625
    assert ttc((0,0),(0,0),1)==0
    assert ttc((2,0),(-1,0),1)==inf
    assert ttc((2,0),(0,0),1)==inf
    assert isclose(ttc((2,1),(1,0),1),2)
    assert collision((2,0),(1,0),1,1)
    assert not collision((2,0),(1,0),1,.99)
    assert select((4,0),(-.5,0),.8,3,[(1,0),(.5,0),(1,.6),(0,0)],(1,0))==(.5,0)
    assert select((0,0),(0,0),1,3,[(1,0),(0,0)],(1,0)) is None
    brake_cases=0
    for v,w,tau,B,R in product((0.,.6,1.2,2.),(0.,.5,1.),(0.,.2,.4),(.5,1.,2.),(.5,.8)):
        duration=tau+v/B
        robot=v*tau+v*(duration-tau)-.5*B*(duration-tau)**2
        reference=R+robot+w*duration
        assert isclose(stop_distance(v,w,tau,B,R),reference,abs_tol=1e-10)
        brake_cases+=1
    assert brake_cases==216
    assert isclose(stop_distance(1.2,.5,.2,1.,.8),2.46)
    print("PASS",checked,"collision cases;",hits,"contacts;",brake_cases,"braking cases")
if __name__=="__main__": main()
