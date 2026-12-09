"""Small positive fault tree: exact enumeration, cut sets, BDD and importance."""
import json
from pathlib import Path
from itertools import product, combinations
from functools import lru_cache
from math import prod, isclose
ROOT=Path(__file__).resolve().parents[2]/"validation"
def load(n): return json.loads((ROOT/n).read_text(encoding="utf-8"))
def evaluate(n,x):
    if isinstance(n,str): return x[n]
    if n["op"]=="OR": return any(evaluate(a,x) for a in n["args"])
    if n["op"]=="AND": return all(evaluate(a,x) for a in n["args"])
    raise ValueError("unknown gate")
def minimize(sets):
    out=[]
    for s in sorted(set(sets),key=lambda x:(len(x),sorted(x))):
        if not any(t<=s for t in out): out.append(s)
    return out
def cuts(n):
    if isinstance(n,str): return [frozenset([n])]
    children=[cuts(a) for a in n["args"]]
    if n["op"]=="OR": return minimize(s for a in children for s in a)
    if n["op"]=="AND": return minimize(frozenset().union(*a) for a in product(*children))
    raise ValueError("unknown gate")
def exact(tree,p):
    keys=list(p)
    return sum(prod(p[k] if v else 1-p[k] for k,v in zip(keys,vals))
               for vals in product((False,True),repeat=len(keys))
               if evaluate(tree,dict(zip(keys,vals))))
def inclusion(sets,p):
    return sum((-1)**(j+1)*prod(p[k] for k in frozenset().union(*group))
               for j in range(1,len(sets)+1) for group in combinations(sets,j))
def bdd(tree,p,order):
    nodes=[None,None]; unique={}
    def build(i,x):
        if i==len(order): return int(evaluate(tree,x))
        v=order[i]; lo=build(i+1,{**x,v:False}); hi=build(i+1,{**x,v:True})
        if lo==hi: return lo
        key=(v,lo,hi)
        if key not in unique: unique[key]=len(nodes); nodes.append(key)
        return unique[key]
    root=build(0,{})
    @lru_cache(None)
    def q(i):
        if i<2: return float(i)
        v,lo,hi=nodes[i]; return (1-p[v])*q(lo)+p[v]*q(hi)
    return q(root),len(nodes)-2
def main():
    d=load("ch15-fault-tree.json"); f=load("ch14-fmea.json"); h=load("ch13-hazard-register.json")
    assert all(m in {x["id"] for x in f["modes"]} for e in d["events"] for m in e["modes"])
    assert set(d["hazards"])<={x["id"] for x in h["hazards"]}
    p={e["id"]:e["p"] for e in d["events"]}; tree=d["tree"]
    assert len(p)==len(d["events"]) and all(0<=v<=1 for v in p.values())
    cs=cuts(tree); q=exact(tree,p)
    assert set(cs)==set(map(frozenset,[["C"],["B"],["S","V"],["N","V"]]))
    assert isclose(q,inclusion(cs,p),abs_tol=1e-14)
    c,b,s,n,v=(p[k] for k in "CBSNV")
    closed=1-(1-c)*(1-b)*(1-v*(s+n-s*n))
    assert isclose(q,closed,abs_tol=1e-14)
    for order in (list(p),list("SNCBV")):
        qb,nn=bdd(tree,p,order)
        assert isclose(q,qb,abs_tol=1e-14)
        print("BDD",order,nn,qb)
    print("Q",q,"cut upper",sum(prod(p[k] for k in a) for a in cs))
    for k in p:
        q0=exact(tree,{**p,k:0}); q1=exact(tree,{**p,k:1})
        assert q0<=q<=q1
        print(k,"Birnbaum",q1-q0,"FV",(q-q0)/q,"RAW",q1/q,"RRW",q/q0 if q0 else None)
    print("All 13 assertion evaluations passed.")
if __name__=="__main__": main()
