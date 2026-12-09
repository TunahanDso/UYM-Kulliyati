"""Synthetic HRA timing and conditional dependence; no calibrated human error rates."""
import json
from pathlib import Path
from itertools import product
from math import prod, isclose
ROOT=Path(__file__).resolve().parents[2]/"validation"
def load(name): return json.loads((ROOT/name).read_text(encoding="utf-8"))
def timeprob(r,durations,b):
    return sum(prod((1-f) if i else f for i,f in zip(bits,r["fast"]))
               for bits in product((0,1),repeat=3)
               if sum(d[i] for d,i in zip(durations,bits))<=b)
def main():
    d=load("ch18-human-factors.json"); st=load("ch17-stpa.json"); eta=load("ch16-event-tree.json")
    for t in d["tasks"]:
        assert all(u in {x["id"] for x in st["ucas"]} for u in t.get("ucas",[]))
        assert not t.get("constraint") or t["constraint"] in {x["id"] for x in st["constraints"]}
        assert not t.get("barrier") or t["barrier"] in {x["id"] for x in eta["barriers"]}
    rs=d["regimes"]; ds=d["durations_s"]; b=d["deadline_s"]
    assert isclose(sum(r["weight"] for r in rs),1)
    ss=[]
    for r in rs:
        f1,f2,f3=r["fast"]; g=timeprob(r,ds,b); c=prod(r["correct"])
        assert isclose(g,f2*(f1+(1-f1)*f3))
        assert timeprob(r,ds,2)==0
        assert isclose(timeprob(r,ds,9),1)
        ss.append(c*g)
        print(r["id"],c,g,c*g)
    s=sum(r["weight"]*v for r,v in zip(rs,ss))
    p1,p2=[sum(r["weight"]*r["check_failure"][i] for r in rs) for i in range(2)]
    j=sum(r["weight"]*prod(r["check_failure"]) for r in rs)
    assert j>p1*p2
    assert isclose(j,.00654)
    a=d["alarm"]; ppv=a["prevalence"]*a["sensitivity"]/(a["prevalence"]*a["sensitivity"]+(1-a["prevalence"])*(1-a["specificity"]))
    assert isclose(ppv,95/293)
    print("success",s,"failure",1-s,"joint",j,"independent",p1*p2,"ratio",j/(p1*p2),"PPV",ppv)
if __name__=="__main__": main()
