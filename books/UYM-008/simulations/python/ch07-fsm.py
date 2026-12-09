"""Finite executive model; does not validate physical sensor events."""
from itertools import combinations
from collections import deque

Q=("IDLE","NAV","SERVICE","RECOVER","DONE","FAULT")
NORMAL={"NAV","SERVICE"}
EVENTS=("FAULT_EVENT","ODD_LOST","CANCEL","TIMEOUT","STOPPED",
        "RESET","SERVED","ARRIVED","START")
LOCAL={("IDLE","START"):"NAV",("NAV","ARRIVED"):"SERVICE",
       ("SERVICE","SERVED"):"DONE",("RECOVER","STOPPED"):"IDLE",
       ("RECOVER","TIMEOUT"):"FAULT",("DONE","RESET"):"IDLE",
       ("FAULT","RESET"):"IDLE"}

def single(q,e):
    if e=="FAULT_EVENT": return "FAULT"
    if q in NORMAL:
        if e in {"ODD_LOST","CANCEL"}: return "RECOVER"
        if e=="TIMEOUT": return "FAULT"
    return LOCAL.get((q,e),q)

def step(q,events,priority=EVENTS):
    events=set(events)
    if q not in Q or not events<=set(EVENTS): raise ValueError("invalid input")
    if "FAULT_EVENT" in events: return "FAULT"
    for e in priority:
        if e in events:
            nxt=single(q,e)
            if nxt!=q: return nxt
    return q

def normal(q): return q in NORMAL

def groups():
    for k in range(len(EVENTS)+1):
        yield from combinations(EVENTS,k)

def reach():
    seen={"IDLE":()}; queue=deque(seen)
    while queue:
        q=queue.popleft()
        for e in EVENTS:
            nxt=step(q,(e,))
            if nxt not in seen:
                seen[nxt]=seen[q]+(e,);queue.append(nxt)
    return seen

def main():
    count=0
    for q in Q:
        for events in groups():
            nxt=step(q,events);count+=1
            assert nxt in Q and nxt==step(q,reversed(events))
            if nxt not in NORMAL: assert not normal(nxt)
            if "FAULT_EVENT" in events: assert nxt=="FAULT"
            if q in NORMAL and {"ODD_LOST","CANCEL"} & set(events):
                assert nxt in {"FAULT","RECOVER"}
            if q=="RECOVER" and nxt=="IDLE": assert "STOPPED" in events
            if q=="FAULT" and nxt!="FAULT": assert "RESET" in events
            if nxt=="DONE" and q!="DONE": assert q=="SERVICE" and "SERVED" in events
    assert count==3072 and set(reach())==set(Q)
    mutant=("SERVED",)+tuple(e for e in EVENTS if e!="SERVED")
    assert step("SERVICE",("CANCEL","SERVED"),mutant)=="DONE"
    assert step("SERVICE",("CANCEL","SERVED"))=="RECOVER"
    assert step("FAULT",("FAULT_EVENT","RESET"))=="FAULT"
    print("PASS",count,"state/event-set pairs; reachable",reach())
    print("Mutant counterexample: SERVICE + CANCEL/SERVED -> DONE")
if __name__=="__main__": main()
