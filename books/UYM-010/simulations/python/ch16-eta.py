"""Educational ETA linked to the preceding FTA; exact conditional calculations."""
import json
from pathlib import Path
from itertools import product
from math import prod, isclose, expm1
ROOT=Path(__file__).resolve().parents[2]/"validation"
def load(name): return json.loads((ROOT/name).read_text(encoding="utf-8"))
def ev(n,x):
    if isinstance(n,str): return x[n]
    if n["op"]=="AND": return all(ev(a,x) for a in n["args"])
    if n["op"]=="OR": return any(ev(a,x) for a in n["args"])
    raise ValueError("unknown gate")
def exact(f):
    p={x["id"]:x["p"] for x in f["events"]}; keys=list(p)
    return sum(prod(p[k] if v else 1-p[k] for k,v in zip(keys,bits))
               for bits in product((False,True),repeat=len(keys))
               if ev(f["tree"],dict(zip(keys,bits))))
def paths(q,e,m):
    if not all(0<=v<=1 for v in (q,e,m)): raise ValueError("invalid probability")
    return (1-q,q*(1-e),q*e*(1-m),q*e*m)
def main():
    d=load("ch16-event-tree.json"); f=load(d["fta"]); h=load("ch13-hazard-register.json"); r=load("ch05-requirements.json")
    assert set(d["hazards"])<=set(f["hazards"])
    assert all(a in {x["id"] for x in h["actions"]} for b in d["barriers"] for a in b["actions"])
    assert all(a in {x["id"] for x in r["requirements"]} for b in d["barriers"] for a in b["requirements"])
    q=exact(f); nu=d["initiator"]["frequency_per_year"]; c=d["conditional"]; e=c["exposure_given_top"]; m=c["mitigation_failure_given_top_and_exposure"]
    ps=paths(q,e,m)
    assert isclose(q,.002392159447,abs_tol=1e-14)
    assert isclose(sum(ps),1)
    assert isclose(sum(nu*x for x in ps),nu)
    assert paths(0,e,m)==(1,0,0,0)
    for s,p in zip(d["end_states"],ps): print(s["id"],p,nu*p)
    print("10-year Poisson probability", -expm1(-10*nu*ps[-1]))
    z=d["environment"]; w=z["weight_high"]; qh=z["top_given_high"]; ql=(q-w*qh)/(1-w)
    assert 0<=ql<=1
    assert isclose(w*qh+(1-w)*ql,q)
    posterior=w*qh/q; mh=z["mitigation_failure_high"]; ml=z["mitigation_failure_normal"]
    ep=z["exposure_constant"]
    direct=nu*ep*(w*qh*mh+(1-w)*ql*ml)
    conditional=nu*q*ep*(posterior*mh+(1-posterior)*ml)
    naive=nu*q*ep*(w*mh+(1-w)*ml)
    assert isclose(direct,conditional,abs_tol=1e-14)
    assert direct>naive
    print("q_normal",ql,"posterior",posterior,"correct",direct,"naive",naive,"ratio",direct/naive)
    print("11 assertion statements passed; no safety approval.")
if __name__=="__main__": main()
