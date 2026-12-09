"""Educational independent component RBD models, not a safety certification."""
from itertools import product, combinations
from math import prod, comb, isclose, sqrt
from random import Random

PATHS=((0,1),(2,3),(0,4,3),(2,4,1))

def bridge(x):
    return any(all(x[i] for i in path) for path in PATHS)

def exact(p, phi):
    return sum(prod(pi if bit else 1-pi for pi,bit in zip(p,x))
               for x in product((0,1),repeat=len(p)) if phi(x))

def kout(p,k):
    if not 0<=k<=len(p) or any(not 0<=v<=1 for v in p):
        raise ValueError('invalid input')
    a=[1.]+[0.]*len(p)
    for i,v in enumerate(p):
        for j in range(i+1,0,-1):
            a[j]=a[j]*(1-v)+a[j-1]*v
        a[0]*=1-v
    return sum(a[k:])

def minimal_sets(n, predicate):
    out=[]
    for k in range(n+1):
        for c in combinations(range(n),k):
            s=frozenset(c)
            if not any(q<=s for q in out) and predicate(s): out.append(s)
    return out

def importance(p,phi,i):
    a=list(p); b=list(p); a[i]=1.; b[i]=0.
    return exact(a,phi)-exact(b,phi)

def main():
    p=[.9]*5
    r=exact(p,bridge)
    p0=p.copy(); p0[4]=0.
    p1=p.copy(); p1[4]=1.
    assert isclose(r, .9*exact(p1,bridge)+.1*exact(p0,bridge))
    assert isclose(exact(p0,bridge),1-(1-.9**2)**2)
    assert isclose(exact(p1,bridge),(1-.1**2)**2)
    for k in range(1,6):
        assert isclose(kout(p,k),sum(comb(5,j)*.9**j*.1**(5-j) for j in range(k,6)))
    q=[.9,.8,.7]
    assert isclose(kout(q,2),exact(q,lambda x:sum(x)>=2))
    paths=minimal_sets(5,lambda s:bridge([i in s for i in range(5)]))
    cuts=minimal_sets(5,lambda s:not bridge([i not in s for i in range(5)]))
    assert set(paths)==set(map(frozenset,PATHS))
    assert len(cuts)==4
    I=[importance(p,bridge,i) for i in range(5)]
    assert all(0<=x<=1 for x in I)
    assert isclose(r,.97848)
    rng=Random(9010); N=200000
    count=sum(bridge([rng.random()<v for v in p]) for _ in range(N))
    phat=count/N; se=sqrt(r*(1-r)/N)
    assert abs(phat-r)<5*se
    print('bridge',r,'paths', [sorted(x) for x in paths], 'cuts',[sorted(x) for x in cuts])
    print('importance',I,'cut union upper',sum(prod(1-p[i] for i in x) for x in cuts))
    print('N',N,'success',count,'estimate',phat,'analytic SE',se)
    print('2of3',kout([.9]*3,2),'heterogeneous 2of3',kout(q,2))
    print('All assertion statements passed.')

if __name__=='__main__': main()
