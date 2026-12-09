"""Educational CTMC models, not product safety evidence."""
from math import exp, isclose, sqrt
from random import Random


def evolve(p, Q, t, tol=1e-13):
    n=len(p)
    assert t>=0 and 0<tol<1 and len(Q)==n
    assert all(len(row)==n and abs(sum(row))<1e-12 and all(v>=0 for j,v in enumerate(row) if j!=i) for i,row in enumerate(Q))
    assert all(v>=0 for v in p) and isclose(sum(p),1.)
    nu=max(-Q[i][i] for i in range(n))
    if nu==0 or t==0: return list(p)
    # Split to avoid exp underflow; truncation error per segment <= tol/m.
    m=max(1, int(nu*t/20)+1)
    z=nu*t/m
    P=[[float(i==j)+Q[i][j]/nu for j in range(n)] for i in range(n)]
    for _ in range(m):
        v=list(p); w=exp(-z); mass=w; out=[w*x for x in v]; k=0
        while 1-mass>tol/m and k<10000:
            k+=1
            v=[sum(v[i]*P[i][j] for i in range(n)) for j in range(n)]
            w*=z/k; mass+=w
            out=[a+w*b for a,b in zip(out,v)]
            if k>z and w==0: break
        if 1-mass>max(tol/m,2e-15): raise ArithmeticError('tail tolerance not reached')
        p=out
    return p


def generators(lam,mu):
    return [[-2*lam,2*lam,0.],[mu,-(mu+lam),lam],[0.,mu,-mu]], [[-2*lam,2*lam,0.],[mu,-(mu+lam),lam],[0.,0.,0.]]


def simulate(Q,t,n,seed):
    rng=Random(seed); up=0
    for _ in range(n):
        time=0.; i=0
        while -Q[i][i]>0:
            rate=-Q[i][i]; time+=rng.expovariate(rate)
            if time>t: break
            u=rng.random()*rate; accum=0.
            for j,v in enumerate(Q[i]):
                if j==i: continue
                accum+=v
                if u<accum:
                    i=j; break
            else: raise ArithmeticError('invalid jump weights')
        up+=i!=2
    return up


def main():
    lam=.001; mu=.01; t=1000.; p=[1.,0.,0.]
    Q,Qabs=generators(lam,mu)
    A=sum(evolve(p,Q,t)[:2]); R=sum(evolve(p,Qabs,t)[:2])
    mttf=(mu+3*lam)/(2*lam**2)
    rho=lam/mu; pi=[1,2*rho,2*rho*rho]; pi=[x/sum(pi) for x in pi]
    assert abs(sum(evolve(p,Q,t))-1)<1e-11
    assert R<A
    assert isclose(sum(evolve(p,generators(lam,0)[1],t)[:2]),1-(1-exp(-lam*t))**2,rel_tol=1e-11)
    assert max(abs(a-b) for a,b in zip(evolve(pi,Q,t),pi))<1e-11
    assert isclose(mttf,6500.)
    assert isclose(sum(evolve([1.,0.],[[-lam,lam],[mu,-mu]],t)[:1]),mu/(lam+mu)+lam/(lam+mu)*exp(-(lam+mu)*t),rel_tol=1e-11)
    N=100000
    a=simulate(Q,t,N,10010); r=simulate(Qabs,t,N,10011)
    assert abs(a/N-A)<5*sqrt(A*(1-A)/N)
    assert abs(r/N-R)<5*sqrt(R*(1-R)/N)
    print(f'A={A:.12f} R={R:.12f} steady_A={1-pi[2]:.12f} MTTF={mttf:.6f}')
    print(f'N={N} availability_count={a} reliability_count={r}')
    print('All 8 assertions passed.')

if __name__=='__main__': main()
