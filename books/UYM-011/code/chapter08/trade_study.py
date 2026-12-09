"""Synthetic finite-candidate design trade study. Standard library only."""
import csv
import hashlib
import json
import math
from pathlib import Path

def speed(J,b,tau,T):
    if any(not math.isfinite(x) or x<=0 for x in (J,b,tau,T)):
        raise ValueError("positive finite model parameters required")
    return tau/b*(-math.expm1(-b*T/J))

def evaluate(doc,error=0):
    if not math.isfinite(error) or error<0:
        raise ValueError("nonnegative error bound required")
    rows=[]
    k=1+doc["tolerance_fraction"]
    for c in doc["candidates"]:
        nominal=speed(c["J"],c["b"],c["tau"],doc["deadline_s"])
        worst=speed(k*c["J"],k*c["b"],c["tau"],doc["deadline_s"])
        margin=worst-doc["target_rad_s"]-error
        time_margin=doc["local_limit_ms"]-c["local_ms"]
        rows.append({**c,"nominal":nominal,"worst":worst,
                     "margin":margin,"time_margin":time_margin,
                     "feasible":margin>=0 and time_margin>=0})
    return rows

def objectives(r):
    return (r["cost"],r["power"],-r["worst"])

def dominates(a,b):
    x,y=objectives(a),objectives(b)
    return all(i<=j for i,j in zip(x,y)) and any(i<j for i,j in zip(x,y))

def pareto(rows):
    f=[r for r in rows if r["feasible"]]
    return [r["id"] for r in f if not any(dominates(s,r) for s in f if s is not r)]

def scores(rows,weights,reference=None):
    if len(weights)!=3 or any(w<0 or not math.isfinite(w) for w in weights) or not math.isclose(sum(weights),1):
        raise ValueError("weights must sum to one")
    f=[r for r in rows if r["feasible"]]
    ref=f if reference is None else reference
    if not f or not ref:
        return {}
    bounds=[(min(objectives(r)[i] for r in ref),max(objectives(r)[i] for r in ref)) for i in range(3)]
    return {r["id"]:sum(w*((hi-v)/(hi-lo) if hi>lo else 1)
             for w,v,(lo,hi) in zip(weights,objectives(r),bounds)) for r in f}

def main():
    root=Path(__file__).parent
    raw=(root/"candidates.json").read_bytes()
    doc=json.loads(raw)
    rows=evaluate(doc)
    robust=evaluate(doc,doc["model_error_rad_s"])
    assert pareto(rows)==["A","B","C"]
    assert [r["id"] for r in rows if r["feasible"]]==["A","B","C","E"]
    assert [r["id"] for r in robust if r["feasible"]]==["B","C"]
    assert [r["id"] for r in evaluate(doc,.15) if r["feasible"]]==["C"]
    cost=scores(rows,(.5,.2,.3)); performance=scores(rows,(.2,.2,.6))
    assert max(cost,key=cost.get)=="A"
    assert max(performance,key=performance.get)=="C"
    with (root/"trade_results.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    print(json.dumps({"input_sha256":hashlib.sha256(raw).hexdigest(),
          "pareto":pareto(rows),"cost_priority":cost,"performance_priority":performance,
          "feasible_with_model_error":[r["id"] for r in robust if r["feasible"]]},indent=2))

if __name__=="__main__":
    main()
