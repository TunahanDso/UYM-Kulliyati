"""Two-thruster constrained allocation and PI anti-windup demonstration."""
from itertools import product
from math import isfinite, isclose

def clip(v,lo,hi):
    return max(lo,min(hi,v))

def cost(f,F,D,wF,wM):
    L,R=f
    return wF*(L+R-F)**2+wM*(R-L-D)**2

def validate(F,D,wF,wM,Lmax,Rmax):
    if not all(isfinite(x) for x in (F,D,wF,wM,Lmax,Rmax)):
        raise ValueError("nonfinite")
    if min(wF,wM)<=0 or min(Lmax,Rmax)<0:
        raise ValueError("invalid bounds")

def allocate(F,D,wF,wM,Lmax,Rmax):
    validate(F,D,wF,wM,Lmax,Rmax)
    candidates=[]
    free=((F-D)/2,(F+D)/2)
    if 0<=free[0]<=Lmax and 0<=free[1]<=Rmax:
        candidates.append(free)
    for L in (0.,Lmax):
        R=clip((wF*(F-L)+wM*(D+L))/(wF+wM),0,Rmax)
        candidates.append((L,R))
    for R in (0.,Rmax):
        L=clip((wF*(F-R)+wM*(R-D))/(wF+wM),0,Lmax)
        candidates.append((L,R))
    return min(candidates,key=lambda f:cost(f,F,D,wF,wM))

def reference(F,D,wF,wM,Lmax,Rmax):
    validate(F,D,wF,wM,Lmax,Rmax)
    def inner(L):
        R=clip((wF*F+wM*D+(wM-wF)*L)/(wF+wM),0,Rmax)
        return L,R
    lo,hi=0.,Lmax
    for _ in range(100):
        a=lo+(hi-lo)/3;b=hi-(hi-lo)/3
        if cost(inner(a),F,D,wF,wM)<=cost(inner(b),F,D,wF,wM): hi=b
        else: lo=a
    return min((inner(0.),inner(Lmax),inner((lo+hi)/2)),
               key=lambda f:cost(f,F,D,wF,wM))

def pi(antiwindup):
    y=I=0.;dt=.01;iae=0.;saturated_after=0
    history=[]
    for k in range(1000):
        r=2. if k<500 else .5
        e=r-y;raw=2*e+I;u=clip(raw,0.,1.)
        if k>=500:
            iae+=abs(e)*dt
            saturated_after+=int(raw>1. or raw<0.)
        history.append((k*dt,r,y,I,u,raw))
        I+=dt*(e+((u-raw)/.5 if antiwindup else 0.))
        y+=dt*(-y+u)
        assert 0<=y<=1+1e-12 and 0<=u<=1
    return history,iae,saturated_after*dt,y,I

def main():
    count=0;max_error=0.;exact=0
    for L,R,F,D,wF,wM in product((0.,2.,6.),(0.,2.,6.),(-2.,0.,4.,10.,14.),(-8.,-4.,0.,4.,8.),(.25,1.,4.),(.25,1.,4.)):
        a=allocate(F,D,wF,wM,L,R);b=reference(F,D,wF,wM,L,R)
        assert 0<=a[0]<=L and 0<=a[1]<=R
        err=abs(cost(a,F,D,wF,wM)-cost(b,F,D,wF,wM))
        max_error=max(max_error,err);assert err<1e-8
        possible=0<=(F-D)/2<=L and 0<=(F+D)/2<=R
        assert (cost(a,F,D,wF,wM)<1e-10)==possible
        exact+=possible;count+=1
    assert count==2025
    assert allocate(10,6,1,1,6,6)==(2.,6.)
    a=allocate(10,6,4,1,6,6)
    assert isclose(a[0],3.2) and a[1]==6
    no=pi(False);aw=pi(True)
    assert aw[1]<no[1] and aw[2]<no[2]
    print("PASS",count,"allocation cases; exact",exact,"max cost error",max_error)
    print("PI no anti-windup / back-calculation (IAE, saturation seconds, final y,I):",no[1:],aw[1:])
if __name__=="__main__": main()
