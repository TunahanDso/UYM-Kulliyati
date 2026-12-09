"""Two-state Kalman filter, educational integrity interface."""
from math import isclose, isfinite
from itertools import product

def transpose(a):
    return list(map(list,zip(*a)))

def mul(a,b):
    return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]

def add(a,b):
    return [[x+y for x,y in zip(r,s)] for r,s in zip(a,b)]

def scalar(mu,p,z,r):
    if not all(isfinite(v) for v in (mu,p,z,r)) or min(p,r)<=0:
        raise ValueError("invalid Gaussian parameters")
    k=p/(p+r)
    return mu+k*(z-mu),(1-k)**2*p+k*k*r

def predict(x,p,dt=1.0):
    f=[[1.,dt],[0.,1.]]
    q=[[.04,0.],[0.,.01]]
    return mul(f,x),add(mul(mul(f,p),transpose(f)),q)

def update(x,p,z,r=.16,gate=3.841458820694124):
    if not isfinite(z) or not isfinite(r) or r<=0 or not isfinite(gate) or gate<0:
        raise ValueError("invalid measurement")
    nu=z-x[0][0];s=p[0][0]+r
    if s<=0 or not isfinite(s): raise ValueError("invalid innovation covariance")
    nis=nu*nu/s
    if nis>gate: return x,p,nis,False
    k=[[p[0][0]/s],[p[1][0]/s]]
    a=[[1-k[0][0],0.],[-k[1][0],1.]]
    out=add(x,[[k[0][0]*nu],[k[1][0]*nu]])
    cov=add(mul(mul(a,p),transpose(a)),mul([[r*k[0][0]],[r*k[1][0]]],transpose(k)))
    return out,cov,nis,True

def psd(p):
    return (isclose(p[0][1],p[1][0],abs_tol=1e-12)
            and p[0][0]>=-1e-12 and p[1][1]>=-1e-12
            and p[0][0]*p[1][1]-p[0][1]*p[1][0]>=-1e-12)

def main():
    checked=0
    for p,r,mu,z in product((.01,.04,.1,1.,10.),(.01,.04,.1,1.,10.),range(-4,5),range(-4,5)):
        x,v=scalar(mu,p,z,r)
        refv=1/(1/p+1/r);refx=refv*(mu/p+z/r)
        assert isclose(x,refx,abs_tol=1e-12)
        assert isclose(v,refv,abs_tol=1e-12)
        checked+=1
    assert checked==2025
    x,p=predict([[0.],[1.]],[[.25,0.],[0.,.04]])
    y,c,n,ok=update(x,p,1.4)
    assert ok and isclose(y[0][0],1+.33/.49*.4) and isclose(y[1][0],1+.04/.49*.4)
    assert psd(c) and c[0][0]<p[0][0] and c[1][1]<p[1][1]
    a,b,n2,ok2=update(x,p,3.)
    assert not ok2 and a==x and b==p
    print("PASS:",checked,"scalar comparisons")
    print("Accepted",y,c,n,"Rejected NIS",n2)
if __name__=="__main__": main()
