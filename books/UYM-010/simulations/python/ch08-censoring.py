"""Reproducible right-censoring teaching experiment; not field data."""
import math
import random
from collections import Counter

SMALL=[(100,1),(200,1),(200,0),(300,1),(400,0),(500,1),(500,0),(600,0)]

def km(rows):
    events=Counter(t for t,d in rows if d)
    exits=Counter(t for t,d in rows)
    risk=len(rows); s=1.; H=0.; G=0.; out=[]
    for t in sorted(exits):
        d=events[t]
        if d:
            s*=1-d/risk; H+=d/risk
            G=G+d/(risk*(risk-d)) if risk>d else math.inf
        se=s*math.sqrt(G) if 0<s<1 else None
        if 0<s<1:
            q=math.log(-math.log(s)); w=1.959963984540054*math.sqrt(G)/abs(math.log(s))
            ci=(math.exp(-math.exp(q+w)),math.exp(-math.exp(q-w)))
        else: ci=None
        out.append((t,risk,d,s,H,se,ci))
        risk-=exits[t]
    return out

def exp_fit(rows):
    exposure=sum(t for t,d in rows)
    if exposure<=0: raise ValueError('positive exposure required')
    return sum(d for t,d in rows)/exposure

def weibull_fit(rows):
    if any(t<=0 or d not in (0,1) for t,d in rows): raise ValueError('invalid rows')
    r=sum(d for t,d in rows)
    if not r: raise ValueError('no events: no finite two-parameter MLE')
    logs=[math.log(t) for t,d in rows]; fail=sum(math.log(t) for t,d in rows if d)/r
    def calc(k):
        top=max(logs)*k
        ws=[math.exp(k*x-top) for x in logs]; total=sum(ws)
        score=1/k+fail-sum(x*w for x,w in zip(logs,ws))/total
        return score, (top+math.log(total/r))/k
    lo,hi=.01,1.
    while calc(lo)[0]<=0 and lo>1e-9: lo/=2
    while calc(hi)[0]>0 and hi<1e5: hi*=2
    if calc(lo)[0]<=0 or calc(hi)[0]>=0: raise ValueError('finite root not bracketed')
    for _ in range(70):
        mid=(lo+hi)/2
        if calc(mid)[0]>0: lo=mid
        else: hi=mid
    k=(lo+hi)/2
    return k,math.exp(calc(k)[1])

def b10(k,e): return e*(-math.log(.9))**(1/k)

def rmst(curve,tau):
    if tau<0 or tau>curve[-1][0]: raise ValueError('tau outside observation range')
    s=1.; last=0.; area=0.
    for t,_,_,new,*_ in curve:
        if t>tau: break
        area+=(t-last)*s; last=t; s=new
    return area+(tau-last)*s

def main():
    c=km(SMALL)
    assert math.isclose(c[1][3],.75)
    assert math.isclose(c[2][3],.60)
    assert math.isclose(c[-1][3],.40)
    assert math.isclose(c[-1][4],1/8+1/7+1/5+1/3)
    assert math.isclose(exp_fit(SMALL),4/2800)
    assert math.isclose(rmst(c,600),422.5)
    for row in c: print('small',row)
    print('small RMST',rmst(c,600),'lambda',exp_fit(SMALL))
    rng=random.Random(8010)
    life=[10000*(-math.log1p(-rng.random()))**(1/1.8) for _ in range(300)]
    rows=[(min(t,7000),int(t<=7000)) for t in life]
    k,e=weibull_fit(rows); naive=weibull_fit([(t,1) for t,d in rows]); dropped=weibull_fit([(t,1) for t,d in rows if d])
    print('synthetic n/events/censored',len(rows),sum(d for t,d in rows),sum(1-d for t,d in rows))
    print('true',1.8,10000,b10(1.8,10000))
    print('correct',k,e,b10(k,e),'R7000',math.exp(-(7000/e)**k))
    print('all failed',*naive,b10(*naive)); print('drop censored',*dropped,b10(*dropped))
    print('KM7000',km(rows)[-1][3:]); print('RMST7000',rmst(km(rows),7000))
    boot=[]
    for _ in range(300):
        sample=rng.choices(rows,k=len(rows)); boot.append(b10(*weibull_fit(sample)))
    boot.sort(); print('bootstrap B10 95% nearest-rank',boot[math.ceil(.025*len(boot))-1],boot[math.ceil(.975*len(boot))-1])
    assert abs(k-1.8)<.4 and abs(e-10000)<2000
    assert naive[1]<e and dropped[1]<e
    print('All 8 assertion statements passed.')

if __name__=='__main__': main()
