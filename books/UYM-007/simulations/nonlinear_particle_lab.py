"""Synthetic nonlinear-estimation tests. Requires NumPy and SciPy."""
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.special import logsumexp

def skew(a):
    x,y,z=a
    return np.array([[0,-z,y],[z,0,-x],[-y,x,0]])

def h(x):
    d=np.array([3.,4.])-x[:2]
    return np.array([np.linalg.norm(d),np.arctan2(d[1],d[0])-x[2]])

def jac(x):
    dx,dy=np.array([3.,4.])-x[:2];r=np.hypot(dx,dy)
    return np.array([[-dx/r,-dy/r,0],[dy/r**2,-dx/r**2,-1]])

def central(fun,x,eps=1e-6):
    return np.column_stack([(fun(x+eps*e)-fun(x-eps*e))/(2*eps) for e in np.eye(len(x))])

def main():
    jerr=max(np.max(abs(central(h,x)-jac(x))) for x in [np.array([0.,0.,0.]),np.array([1.,-2.,.3]),np.array([-4.,2.,-.1])])
    assert jerr<1e-8
    a=np.array([.2,-.1,.3]);theta=np.linalg.norm(a);A=skew(a)
    J=np.eye(3)-(1-np.cos(theta))/theta**2*A+(theta-np.sin(theta))/theta**3*(A@A)
    Jnum=central(lambda v:(Rotation.from_rotvec(-a)*Rotation.from_rotvec(v)).as_rotvec(),a)
    jreset=np.max(abs(Jnum-J));assert jreset<1e-8
    sig=np.array([0.,1.,-1.]);wm=np.array([0.,.5,.5]);wc=np.array([2.,.5,.5]);ys=sig**2
    mu=wm@ys;var=wc@(ys-mu)**2;cross=wc@(sig*(ys-mu))
    assert np.allclose([mu,var,cross],[1,2,0])
    grid=np.linspace(-8,8,160001)
    logprior=-grid**2/8
    loglike=-(4-grid**2)**2/.18
    wg=np.exp(logprior+loglike-logsumexp(logprior+loglike))
    target_m2=wg@(grid**2)
    target_pos=wg[grid>0].sum()
    wg2=np.exp(logprior+loglike-(grid-1.9)**2/.5-logsumexp(logprior+loglike-(grid-1.9)**2/.5))
    target_pos2=wg2[grid>0].sum()
    rng=np.random.default_rng(7017)
    N=20000
    stats=[]
    for rep in range(20):
        particles=rng.normal(0,2,N)
        logw=-(4-particles**2)**2/.18
        w=np.exp(logw-logsumexp(logw))
        ess=1/(w@w)
        pos=w[particles>0].sum(); m2=w@(particles**2)
        cdf=np.cumsum(w);cdf[-1]=1.
        idx=np.searchsorted(cdf,(rng.random()+np.arange(N))/N,side="right")
        post=particles[idx]
        lw2=-(post-1.9)**2/.5
        w2=np.exp(lw2-logsumexp(lw2))
        pos2=w2[post>0].sum()
        stats.append([ess,pos,m2,pos2,len(np.unique(idx))])
    stats=np.array(stats)
    assert np.max(abs(stats[:,1]-target_pos))<.08
    assert np.max(abs(stats[:,2]-target_m2))<.06
    assert np.min(stats[:,3])>.999
    print("range-bearing jac error",jerr,"reset jac error",jreset,"UT",mu,var,cross)
    print("grid",target_m2,target_pos,target_pos2)
    print("PF mean",stats.mean(0),"min",stats.min(0),"max",stats.max(0))

if __name__=="__main__": main()
