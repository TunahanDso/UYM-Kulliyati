"""UYM-008 chapter 3: finite MDP and one-step information value."""
from math import isclose, isfinite

S,G,F="S","G","F"
MODEL={S:{"K":[(G,.7,10),(S,.2,-1),(F,.1,-8)],
          "U":[(G,1.,6.5)]},
       G:{"stay":[(G,1.,0.)]},F:{"stay":[(F,1.,0.)]}}

def validate(model):
    for s,actions in model.items():
        if not actions: raise ValueError("empty action set")
        for row in actions.values():
            if any(t not in model or not isfinite(p) or p<0 or not isfinite(r)
                   for t,p,r in row) or not isclose(sum(p for _,p,_ in row),1.,abs_tol=1e-12,rel_tol=0):
                raise ValueError("invalid transition row")

def bellman(model,v,gamma):
    q={s:{a:sum(p*(r+gamma*v[t]) for t,p,r in row)
          for a,row in actions.items()} for s,actions in model.items()}
    return {s:max(acts.values()) for s,acts in q.items()}, {s:max(acts,key=acts.get) for s,acts in q.items()}

def solve(model,gamma=.9,tol=1e-11,max_iter=10000):
    validate(model)
    if not 0<=gamma<1 or not isfinite(tol) or tol<=0: raise ValueError("invalid solver")
    v=dict.fromkeys(model,0.)
    for i in range(max_iter):
        nxt,policy=bellman(model,v,gamma)
        res=max(abs(nxt[s]-v[s]) for s in model)
        if res<=tol:
            return v,policy,res,i+1
        v=nxt
    raise RuntimeError("iteration limit")

def posterior(prior,sensitivity,false_positive,positive):
    if not all(isfinite(x) and 0<=x<=1 for x in (prior,sensitivity,false_positive)):
        raise ValueError("invalid probability")
    l1,l0=(sensitivity,false_positive) if positive else (1-sensitivity,1-false_positive)
    z=prior*l1+(1-prior)*l0
    return (None,0.) if z==0 else (prior*l1/z,z)

def info(prior=.6,cost=.5):
    if not isfinite(cost) or cost<0: raise ValueError("invalid cost")
    direct=lambda p:max(20*p-12,2.)
    baseline=direct(prior)
    gross=0.
    for obs in (True,False):
        p,z=posterior(prior,.9,.2,obs)
        if z: gross+=z*direct(p)
    return baseline,gross-cost,gross-baseline

def main():
    v,policy,res,n=solve(MODEL)
    analytic=6/.82
    assert policy[S]=="K"
    assert abs(v[S]-analytic)<=res/(1-.9)+1e-12
    assert v[G]==v[F]==0
    one,p1=bellman(MODEL,dict.fromkeys(MODEL,0.),.9)
    two,p2=bellman(MODEL,one,.9)
    assert p1[S]=="U" and p2[S]=="K"
    assert isclose(two[S],7.17)
    v0,p0,_,_=solve(MODEL,0)
    assert v0[S]==6.5 and p0[S]=="U"
    crossing=(7.8-6.5*.82)/18
    assert isclose((7.8-18*crossing)/.82,6.5)
    plus,zp=posterior(.6,.9,.2,True)
    minus,zm=posterior(.6,.9,.2,False)
    assert isclose(zp+zm,1)
    assert isclose(plus,.54/.62) and isclose(minus,.06/.38)
    assert isclose(zp*plus+zm*minus,.6)
    baseline,sense,voi=info()
    assert isclose(baseline,2) and isclose(sense,3.62) and isclose(voi,2.12)
    assert voi<=.6*8+.4*2-baseline
    assert posterior(0,.9,0,True)==(None,0.)
    try: validate({S:{"K":[(S,.5,0)]}})
    except ValueError: pass
    else: raise AssertionError("bad row accepted")
    print(f"MDP V={v[S]:.9f}, policy={policy[S]}, residual={res:.3g}, iterations={n}")
    print(f"POMDP posteriors={plus:.6f}, {minus:.6f}; net sensing value={sense:.2f}")
    print("PASS: policy, residual, probability, information and invalid-row assertions")

if __name__=="__main__": main()
