"""Two-step scalar MPC: finite active-set enumeration and reduced reference."""
from itertools import product, combinations
from math import isfinite, isclose

EPS=1e-9

def cost(x,r,u):
    a,b=u
    return (x+a)**2+(x+a+b)**2+r*(a*a+b*b)

def data(x,r,U,X,T):
    if not all(isfinite(v) for v in (x,r,U,X,T)) or min(r,U,X)<=0 or T<0:
        raise ValueError("invalid parameters")
    H=((2*(2+r),2.),(2.,2*(1+r)))
    f=(4*x,2*x)
    G=((1,0,U),(-1,0,U),(0,1,U),(0,-1,U),
       (1,0,X-x),(-1,0,X+x),(1,1,T-x),(-1,-1,T+x))
    return H,f,G

def solve2(a,b,c,d,e,f):
    det=a*d-b*c
    if abs(det)<1e-14: return None
    return ((e*d-b*f)/det,(a*f-e*c)/det)

def qp(x,r,U,X,T):
    H,f,G=data(x,r,U,X,T)
    a,b=H[0];c,d=H[1]
    free=solve2(a,b,c,d,-f[0],-f[1])
    candidates=[free]
    for p,q,h in G:
        normal=solve2(a,b,c,d,p,q)
        lam=(p*free[0]+q*free[1]-h)/(p*normal[0]+q*normal[1])
        candidates.append(tuple(z-lam*n for z,n in zip(free,normal)))
    for (p,q,h),(P,Q,Hh) in combinations(G,2):
        z=solve2(p,q,P,Q,h,Hh)
        if z is not None: candidates.append(z)
    valid=[z for z in candidates if all(p*z[0]+q*z[1]<=h+EPS for p,q,h in G)]
    return min(valid,key=lambda z:cost(x,r,z),default=None)

def reference(x,r,U,X,T):
    data(x,r,U,X,T)
    lo=max(-U,-X-x,-T-U-x);hi=min(U,X-x,T+U-x)
    if lo>hi: return None
    def inner(a):
        low=max(-U,-T-x-a);high=min(U,T-x-a)
        b=max(low,min(high,-(x+a)/(1+r)))
        return (a,b)
    left,right=lo,hi
    ratio=(5**.5-1)/2
    for _ in range(100):
        m=right-ratio*(right-left);n=left+ratio*(right-left)
        if cost(x,r,inner(m))<=cost(x,r,inner(n)): right=n
        else: left=m
    return min((inner(lo),inner(hi),inner((left+right)/2)),key=lambda z:cost(x,r,z))

def main():
    feasible=infeasible=0;max_error=0.
    for i,r,U,X,T in product(range(-8,9),(.1,.5,2.),(.5,1.,2.),(1.,3.),(0.,.5,1.)):
        x=i/2
        a,b=qp(x,r,U,X,T),reference(x,r,U,X,T)
        assert (a is None)==(b is None)
        if a is None: infeasible+=1;continue
        feasible+=1
        err=abs(cost(x,r,a)-cost(x,r,b));max_error=max(max_error,err)
        assert err<1e-8
        assert all(p*a[0]+q*a[1]<=h+EPS for p,q,h in data(x,r,U,X,T)[2])
    assert feasible+infeasible==918
    a=qp(2.,.5,1.,3.,1.)
    assert isclose(a[0],-1.) and isclose(a[1],-2/3)
    assert isclose(cost(2.,.5,a),11/6)
    x=2.;history=[x]
    for _ in range(6):
        u=qp(x,.5,1.,3.,1.)
        assert u is not None
        x+=u[0];history.append(x)
    assert isclose(x,(3/11)**5,abs_tol=1e-10)
    print("PASS",feasible,"feasible;",infeasible,"infeasible; max cost error",max_error)
    print("Closed-loop",history)
if __name__=="__main__": main()
