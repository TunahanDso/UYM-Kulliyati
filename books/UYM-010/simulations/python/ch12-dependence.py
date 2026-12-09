"""Illustrative common-shock and latent-environment models, not field evidence."""
from itertools import combinations, product
from math import comb, exp, expm1, isclose, sqrt
from random import Random

def shock_rates(n, marginal, alpha):
    if len(alpha)!=n or min(alpha)<0 or not isclose(sum(alpha),1) or marginal<0:
        raise ValueError('invalid parameters')
    mean=sum((j+1)*a for j,a in enumerate(alpha))
    return [(sum(1<<i for i in s), n*marginal*alpha[k-1]/(mean*comb(n,k)))
            for k in range(1,n+1) for s in combinations(range(n),k)]

def exact(n, rates, t):
    p=[1.]+[0.] * ((1<<n)-1)
    for mask,rate in rates:
        q=-expm1(-rate*t); new=[0.]*len(p)
        for x,v in enumerate(p):
            new[x]+=v*(1-q); new[x|mask]+=v*q
        p=new
    return p

def failure(p,n,k):
    return sum(v for mask,v in enumerate(p) if n-mask.bit_count()<k)

def simulate(n,rates,t,k,N,seed):
    rng=Random(seed); probs=[(mask,-expm1(-r*t)) for mask,r in rates]; fails=0
    for _ in range(N):
        mask=0
        for s,q in probs:
            if rng.random()<q: mask|=s
        fails+=n-mask.bit_count()<k
    return fails

def main():
    n=3; lam=1e-5; t=1000.; N=300000
    models={'independent':(1.,0.,0.),'partial':(.90,.08,.02),'all-shock':(.90,0.,.10)}
    for name,alpha in models.items():
        rates=shock_rates(n,lam,alpha); p=exact(n,rates,t)
        q=-expm1(-lam*t)
        assert isclose(sum(p),1.,abs_tol=1e-12)
        assert all(isclose(sum(v for x,v in enumerate(p) if x&(1<<i)),q,rel_tol=1e-12) for i in range(n))
        if name=='independent': assert isclose(failure(p,n,2),3*q*q*(1-q)+q**3)
        print(name, 'Q2oo3',f'{failure(p,n,2):.12f}', 'Q1oo3',f'{failure(p,n,1):.12f}', 'rates',rates)
        f=simulate(n,rates,t,2,N,12010); r=failure(p,n,2)
        assert abs(f/N-r)<5*sqrt(r*(1-r)/N)
        print('MC',N,f,f'{f/N:.9f}')
    # Conditioned on the shared environment, channels are independent.
    w=.1; low=.005; high=.055; q=(1-w)*low+w*high
    both=(1-w)*low**2+w*high**2
    all3=(1-w)*low**3+w*high**3
    assert isclose(q,.01)
    assert isclose(both-q*q,w*(1-w)*(high-low)**2)
    assert both>q*q and all3>q**3
    print('environment marginal',q,'pair',both,'triple',all3,'corr',(both-q*q)/(q*(1-q)))
    print('13 main assertion evaluations passed.')
if __name__=='__main__': main()
