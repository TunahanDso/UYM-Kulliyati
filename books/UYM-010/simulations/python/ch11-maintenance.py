"""Renewal-reward age replacement; illustrative parameters, no field claim."""
from math import exp, expm1, gamma, log1p, isclose
from random import Random

ETA=1000.; K=2.; CP=200.; CF=1200.; DP=4.; DF=48.

def survival(t,k=K,eta=ETA):
    return exp(-(t/eta)**k)

def integral(t,k=K,eta=ETA,n=512):
    if n<2 or n%2 or t<0: raise ValueError('invalid quadrature')
    dx=t/n
    return dx/3*(1+survival(t,k,eta)+sum((4 if j%2 else 2)*survival(j*dx,k,eta) for j in range(1,n)))

def metrics(t,k=K,eta=ETA,cp=CP,cf=CF,dp=DP,df=DF):
    if t is None: u=eta*gamma(1+1/k); f=1.
    else: u=integral(t,k,eta); f=-expm1(-(t/eta)**k)
    d=dp*(1-f)+df*f; c=cp*(1-f)+cf*f
    return c/(u+d),u/(u+d),f,u,d,c

def optimize(index,lo=50.,hi=4000.):
    # Grid search: no global continuous optimality claim.
    return min(range(int(lo),int(hi)+1,5),key=lambda t: metrics(t)[index]*(1 if index==0 else -1))

def simulate(t,n=200000,seed=11010):
    rng=Random(seed); up=down=cost=0.; failures=0
    for _ in range(n):
        life=ETA*(-log1p(-rng.random()))**(1/K)
        f= t is None or life<=t
        failures+=f; up+=life if f else t
        down+=DF if f else DP; cost+=CF if f else CP
    return cost/(up+down),up/(up+down),failures

def main():
    tc=optimize(0); ta=optimize(1)
    assert isclose(integral(800,1),1000*(1-exp(-.8)),rel_tol=1e-10)
    assert isclose(metrics(None)[3],ETA*gamma(1.5))
    assert metrics(tc)[0]<metrics(None)[0]
    assert metrics(ta)[1]>metrics(None)[1]
    assert tc!=ta
    for t in (tc,ta,None):
        c,a,f,u,d,cost=metrics(t); cm,am,nf=simulate(t)
        assert abs(cm-c)<.015 and abs(am-a)<.001
        print(f't={t} cost={c:.9f} availability={a:.9f} failure_fraction={f:.9f} uptime={u:.6f} downtime={d:.6f} MC_cost={cm:.9f} MC_A={am:.9f} failures={nf}')
    print('All 8 main assertion evaluations passed.')

if __name__=='__main__': main()
