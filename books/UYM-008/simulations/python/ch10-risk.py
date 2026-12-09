"""Discrete decision-risk calculations in Wh; no physical safety certification."""
from math import isclose, isfinite, fsum

LOSSES={"A":(8,14,40),"B":(13,15,18),"C":(10,20,24)}
P=(.7,.2,.1)

def validate(losses,p):
    if not losses or len(losses)!=len(p):
        raise ValueError("dimension")
    if not all(isfinite(x) for x in losses) or not all(isfinite(x) and 0<=x<=1 for x in p):
        raise ValueError("invalid values")
    if not isclose(fsum(p),1.,rel_tol=0,abs_tol=1e-12):
        raise ValueError("probabilities must sum to one")

def mean(losses,p):
    validate(losses,p)
    return fsum(x*q for x,q in zip(losses,p))

def var(losses,p,alpha):
    validate(losses,p)
    if not 0<alpha<1: raise ValueError("alpha")
    accum=0.
    for x,q in sorted(zip(losses,p)):
        accum+=q
        if accum>=alpha-1e-14: return x
    raise AssertionError("missing quantile")

def cvar(losses,p,alpha):
    validate(losses,p)
    if not 0<alpha<1: raise ValueError("alpha")
    remaining=1-alpha
    terms=[]
    for x,q in sorted(zip(losses,p),reverse=True):
        take=min(q,remaining)
        terms.append(x*take)
        remaining-=take
        if remaining<=0: break
    return fsum(terms)/(1-alpha)

def cvar_reference(losses,p,alpha):
    return min(eta+fsum(q*max(x-eta,0.) for x,q in zip(losses,p))/(1-alpha)
               for eta in losses)

def max_regret(matrix):
    best=[min(row[i] for row in matrix.values()) for i in range(len(next(iter(matrix.values()))))]
    return {k:max(x-y for x,y in zip(v,best)) for k,v in matrix.items()}

def pareto(costs):
    return {a for a,x in costs.items() if not any(
        a!=b and all(v<=u for u,v in zip(x,y)) and any(v<u for u,v in zip(x,y))
        for b,y in costs.items())}

def exceed(losses,p,limit):
    validate(losses,p)
    return fsum(q for x,q in zip(losses,p) if x>limit)

def main():
    means={k:mean(v,P) for k,v in LOSSES.items()}
    tails={k:cvar(v,P,.8) for k,v in LOSSES.items()}
    assert all(isclose(means[k],x) for k,x in {"A":12.4,"B":13.9,"C":13.4}.items())
    assert all(isclose(tails[k],x) for k,x in {"A":27,"B":16.5,"C":22}.items())
    assert max_regret(LOSSES)=={"A":22,"B":5,"C":6}
    assert pareto({"A":(0,4),"B":(2,3),"C":(4,0),"D":(3,4)})=={"A","B","C"}
    assert var(LOSSES["A"],P,.8)==14
    assert isclose(exceed(LOSSES["A"],P,25),.1)
    assert exceed(LOSSES["B"],P,25)==exceed(LOSSES["C"],P,25)==0
    robust={k:max(mean(v,(.8-q,.2,q)) for q in (.05,.2)) for k,v in LOSSES.items()}
    assert all(isclose(robust[k],x) for k,x in {"A":15.6,"B":14.4,"C":14.8}.items())
    checked=0
    for i in range(101):
        for j in range(101-i):
            p=(i/100,j/100,(100-i-j)/100)
            for v in LOSSES.values():
                for a in (.1,.5,.8,.9,.95,.99):
                    x,y=cvar(v,p,a),cvar_reference(v,p,a)
                    assert isclose(x,y,rel_tol=1e-10,abs_tol=1e-10)
                    assert min(v)-1e-10<=x<=max(v)+1e-10
                    checked+=1
    assert checked==92718
    assert isclose(cvar((5,5,20),(0,.9,.1),.8),12.5)
    try: mean((1,2),(.4,.4))
    except ValueError: pass
    else: raise AssertionError("bad distribution")
    print("Mean",means,"CVaR",tails,"robust",robust)
    print("PASS:",checked,"discrete CVaR comparisons")
if __name__=="__main__": main()
