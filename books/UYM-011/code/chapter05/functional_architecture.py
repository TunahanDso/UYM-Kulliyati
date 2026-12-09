"""UYM-011 chapter 5: synthetic functional allocation and DAG timing."""
import json
from pathlib import Path
from collections import defaultdict, deque

def critical_path(tasks):
    durations={t["id"]:t["ms"] for t in tasks}
    if len(durations)!=len(tasks) or any(v<0 for v in durations.values()):
        raise ValueError("Invalid task identities or durations")
    incoming={t["id"]:set(t["after"]) for t in tasks}
    outgoing=defaultdict(set)
    for target,parents in incoming.items():
        for parent in parents:
            if parent not in durations:
                raise ValueError("Unknown predecessor")
            outgoing[parent].add(target)
    q=deque(k for k,v in incoming.items() if not v)
    ef={k:durations[k] for k in durations}
    visited=0
    while q:
        u=q.popleft()
        visited+=1
        for v in outgoing[u]:
            ef[v]=max(ef[v],ef[u]+durations[v])
            incoming[v].remove(u)
            if not incoming[v]:
                q.append(v)
    if visited!=len(tasks):
        raise ValueError("Task dependency cycle")
    return ef

def allocation(model):
    fs=model["functions"]
    ls=model["logical"]
    if len(set(fs))!=len(fs) or len(set(ls))!=len(ls):
        raise ValueError("Duplicate identity")
    mapped=defaultdict(set)
    for f,l in model["allocations"]:
        if f not in fs or l not in ls:
            raise ValueError("Unknown allocation endpoint")
        mapped[f].add(l)
    out={}
    for req,required in model["requirements"].items():
        if not required or not set(required)<=set(fs):
            raise ValueError("Invalid requirement mapping")
        out[req]={"covered":all(mapped[f] for f in required),
                  "logical":sorted(set().union(*(mapped[f] for f in required)))}
    return out

def main():
    m=json.loads(Path(__file__).with_name("architecture.json").read_text(encoding="utf-8"))
    cov=allocation(m)
    timing=critical_path(m["tasks"])
    assert all(r["covered"] for r in cov.values())
    assert abs(timing["apply"]-4)<1e-9
    assert abs(timing["publish"]-4.5)<1e-9
    assert abs(sum(t["ms"] for t in m["tasks"])-6)<1e-9
    broken={**m,"allocations":[a for a in m["allocations"] if a[0]!="F-05"]}
    assert not allocation(broken)["R-LOCAL"]["covered"]
    try:
        critical_path([{"id":"x","ms":1,"after":["y"]},{"id":"y","ms":1,"after":["x"]}])
    except ValueError:
        pass
    else:
        raise AssertionError("Cycle accepted")
    print(json.dumps({"coverage":cov,"ideal_finish_ms":timing,"local_margin_ms":5-timing["apply"]},indent=2))
if __name__=="__main__":
    main()
