"""Educational FMEA audit and first-failure criticality."""
import json, math, copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]/"validation"
def load(name): return json.loads((ROOT/name).read_text(encoding="utf-8"))
def audit(d,h,r):
    cs={c["id"]:c for c in d["components"]}
    modes=d["modes"]; hs={x["id"]:x for x in h["rows"]}
    req={x["id"] for x in r["requirements"]}
    if len(cs)!=len(d["components"]) or len({m["id"] for m in modes})!=len(modes): raise ValueError("duplicate")
    for c in cs.values():
        mm=[m for m in modes if m["component"]==c["id"]]
        if not mm: raise ValueError("no modes")
        if c["rate"] is None:
            if any(m["alpha"] is not None or m["beta"] is not None for m in mm): raise ValueError("systematic rate")
        else:
            if c["rate"]<=0 or any(m["alpha"] is None or m["beta"] is None or not 0<=m["alpha"]<=1 or not 0<=m["beta"]<=1 for m in mm): raise ValueError("bad fraction")
            if not math.isclose(sum(m["alpha"] for m in mm),1,abs_tol=1e-12): raise ValueError("normalization")
    for m in modes:
        if m["component"] not in cs or any(type(m[x]) is not int or not 1<=m[x]<=10 for x in ("S","O","D")): raise ValueError("invalid mode")
        if m["deviation"] is not None:
            x=hs.get(m["deviation"])
            if not x or x["action"]!=m["action"] or (x["requirement"] is not None and x["requirement"] not in req): raise ValueError("invalid trace")
        if m["status"]=="closed" and (not m["evidence"] or not m["action"]): raise ValueError("unsupported closure")
def main():
    d=load("ch14-fmea.json"); h=load("ch13-hazard-register.json"); r=load("ch05-requirements.json")
    audit(d,h,r)
    cs={c["id"]:c for c in d["components"]}
    totals={c:0. for c in cs if cs[c]["rate"] is not None}
    for m in d["modes"]:
        rate=cs[m["component"]]["rate"]
        if rate is None:
            print(m["id"],"systematic: unquantified"); continue
        x=rate*d["mission_hours"]; w=m["alpha"]*m["beta"]
        C=w*x; P=w*(-math.expm1(-x))
        assert 0<=P<=C+1e-15
        totals[m["component"]]+=P
        print(m["id"],"RPN",m["S"]*m["O"]*m["D"],"C",C,"P",P)
    print("Illustrative independent OR",1-math.prod(1-p for p in totals.values()))
    for kind in ("alpha","systematic","trace","closure","duplicate"):
        b=copy.deepcopy(d)
        if kind=="alpha": b["modes"][0]["alpha"]=.8
        if kind=="systematic": b["modes"][9]["alpha"]=1
        if kind=="trace": b["modes"][0]["deviation"]="D99"
        if kind=="closure": b["modes"][0]["status"]="closed"
        if kind=="duplicate": b["modes"].append(b["modes"][0])
        try: audit(b,h,r)
        except ValueError: print("Rejected",kind)
        else: raise AssertionError("invalid data accepted")
    print("Educational checks passed; no safety approval.")
if __name__=="__main__": main()
