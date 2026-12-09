"""Finite-state STPA teaching example, not product safety evidence."""
from collections import deque
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]/"validation"
def load(name): return json.loads((ROOT/name).read_text(encoding="utf-8"))
def step(s,e,fixed):
    m,v,a,p=s
    if e=="reset" and m in ("WAIT","STOPPED") and not(v or a or p): return ("READY",v,a,p)
    if e=="start" and m=="READY" and not(v or a or p): return ("RUN",True,False,False)
    if e=="request" and not(p or a) and m!="OFF": return ("STOPPING" if v else "STOPPED",v,a,True)
    if e=="unlock" and p and not a and ((m=="STOPPED" and not v) if fixed else m in ("STOPPING","STOPPED")): return (m,v,True,p)
    if e=="settle" and v and m!="RUN": return ("OFF" if m=="OFF" else "STOPPED",False,a,p)
    if e=="close" and a and not v: return ("OFF" if m=="OFF" else "WAIT",False,False,False)
    if e=="power_loss" and m!="OFF": return ("OFF",v,a,p)
    if e=="power_restore" and m=="OFF": return (("STOPPING" if v else "STOPPED") if p else "WAIT",v,a,p)
    return None
def explore(init,events,fixed):
    queue=deque([(init,())]); seen={init}; edges=0; bad=[]
    while queue:
        s,trace=queue.popleft()
        if s[1] and s[2]: bad.append(trace)
        for e in events:
            t=step(s,e,fixed)
            if t is None: continue
            edges+=1
            if t not in seen: seen.add(t); queue.append((t,trace+(e,)))
    return len(seen),edges,len(bad),bad[0] if bad else None
def audit(d,h,r):
    ids=lambda rows:{x["id"] for x in rows}
    for key in ("actions","ucas","constraints","scenarios"):
        if len(ids(d[key]))!=len(d[key]): raise ValueError("duplicate ID")
    for u in d["ucas"]:
        if u["action"] not in ids(d["actions"]) or u["hazard"] not in ids(h["hazards"]) or u["hazop_action"] not in ids(h["actions"]) or u["constraint"] not in ids(d["constraints"]) or u["scenario"] not in ids(d["scenarios"]) or (u["requirement"] is not None and u["requirement"] not in ids(r["requirements"])): raise ValueError("invalid trace")
        if u["type"] not in ("provided","not_provided","timing","duration"): raise ValueError("invalid category")
        if u["type"]=="duration" and not next(x["continuous"] for x in d["actions"] if x["id"]==u["action"]): raise ValueError("invalid duration")
def main():
    d=load("ch17-stpa.json"); audit(d,load("ch13-hazard-register.json"),load("ch05-requirements.json"))
    p=d["protocol"]; init=tuple(p["initial"]); es=p["events"]
    old=explore(init,es,False); fixed=explore(init,es,True)
    assert old==(15,33,2,("reset","start","request","unlock"))
    assert fixed==(13,28,0,None)
    assert step(init,"start",True) is None
    s=init
    for e in ("reset","start","request"): s=step(s,e,True)
    assert step(s,"unlock",True) is None
    s=step(s,"settle",True); assert step(s,"unlock",True)[2]
    off=step(("RUN",True,False,False),"power_loss",True)
    assert off==("OFF",True,False,False)
    assert step(off,"power_restore",True)==("WAIT",True,False,False)
    print("old",old,"fixed",fixed)
    print("7 assertion evaluations passed; abstract protocol only.")
if __name__=="__main__": main()
