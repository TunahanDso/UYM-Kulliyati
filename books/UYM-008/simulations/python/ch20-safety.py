"""Finite robust safety game and sampled scalar braking shield."""
from itertools import product
from math import sqrt, isclose

def step(x,u,w):
    d,v=x
    vn=max(0,min(3,v+u+w))
    return d-vn,vn

def kernel(W):
    S=set(product(range(9),range(4)));K=S.copy();sizes=[len(K)]
    while True:
        nxt={x for x in S if any(all(step(x,u,w) in K for w in W) for u in (-1,0,1))}
        if nxt==K: return K,sizes
        assert nxt<K
        K=nxt;sizes.append(len(K))

def reserve(v,u,B,W,T):
    b=B-W;a=u+W
    ts=min(T,v/(-a)) if a<0 else T
    vt=max(0.,v+a*T)
    return v*ts+.5*a*ts*ts+vt*vt/(2*b)

def shield(d,v,B,W,T,nom,A=1.):
    b=B-W
    if d<v*v/(2*b)-1e-10: return None
    lo,hi=-B,A
    if reserve(v,hi,B,W,T)<=d: return max(lo,min(hi,nom))
    for _ in range(80):
        m=(lo+hi)/2
        if reserve(v,m,B,W,T)<=d+1e-12: lo=m
        else: hi=m
    return max(-B,min(lo,nom))

def analytic(d,v,B,W,T,nom,A=1.):
    b=B-W
    if d<v*v/(2*b)-1e-10: return None
    if reserve(v,A,B,W,T)<=d: return max(-B,min(A,nom))
    # At a=-v/T, stop at end of hold; required distance v*T/2.
    if d<v*T/2 and v>0:
        a=-v*v/(2*d)
    else:
        # In moving region write z=v+a*T >= 0.
        # reserve = T*(v+z)/2 + z*z/(2*b).
        q=d-v*T/2
        z=2*q/(T/2+sqrt((T/2)**2+2*q/b)) if q>0 else 0.
        # stable quadratic root: numerator 2*q, denominator T/2+sqrt(...)
        a=(z-v)/T
    return max(-B,min(A,a-W,nom))

def main():
    robust,sr=kernel((0,1));nominal,sn=kernel((0,))
    assert robust=={(d,0) for d in range(9)}
    assert nominal=={(d,v) for d,v in product(range(9),range(4)) if d>=v*(v-1)/2}
    for K,W in ((robust,(0,1)),(nominal,(0,))):
        assert all(any(all(step(x,u,w) in K for w in W) for u in (-1,0,1)) for x in K)
    n=0;err=0.
    for v,B,W,T,h,nom in product((0.,.5,1.,2.,3.),(1.,2.),(0.,.5),(.1,.5,1.),(0.,.1,.5,2.),(-2.,0.,1.)):
        d=v*v/(2*(B-W))+h
        a=shield(d,v,B,W,T,nom);r=analytic(d,v,B,W,T,nom)
        assert a is not None and r is not None
        assert -B<=a<=1 and reserve(v,a,B,W,T)<=d+1e-9
        err=max(err,abs(a-r));assert abs(a-r)<1e-8,(d,v,B,W,T,a,r)
        n+=1
    assert n==720
    assert shield(.4,1.,1.5,.5,1.,0.) is None
    assert isclose(reserve(1.,1.,1.5,.5,1.),4.875)
    assert shield(1.5,1.,1.5,.5,1.,1.)<1.
    print("PASS",n,"sample-hold shields; max command error",err)
    print("Kernel sizes",sr,sn)
if __name__=="__main__": main()
