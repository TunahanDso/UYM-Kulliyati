"""Educational digital thread example. Standard library; no real approval."""
import hashlib
import json
import math
from collections import defaultdict, deque
from pathlib import Path

def affected(nodes, edges, seeds):
    nodes=set(nodes)
    if not set(seeds)<=nodes:
        raise ValueError("Unknown seed")
    adj=defaultdict(set)
    for u,v in edges:
        if u not in nodes or v not in nodes:
            raise ValueError("Unknown edge endpoint")
        adj[u].add(v)
    seen=set(seeds)
    q=deque(seen)
    while q:
        for v in adj[q.popleft()]:
            if v not in seen:
                seen.add(v)
                q.append(v)
    return seen

def digest(data):
    # Byte identity, not a signature or semantic equivalence.
    return hashlib.sha256(data).hexdigest()

FIELDS=("requirement","model","parameters","dataset","solver","test","asset")
def reusable(old,new):
    # Strict educational policy: absent/null values cannot match.
    return all(k in old and k in new and old[k] is not None
               and new[k] is not None and old[k]==new[k] for k in FIELDS)

def speed(J,b,tau,T):
    return tau/b*(-math.expm1(-b*T/J))

def main():
    raw=Path(__file__).with_name("thread_example.json").read_bytes()
    m=json.loads(raw)
    result=affected(m["nodes"],m["edges"],["P-J"])
    assert result=={"P-J","M-DYN","C-CTRL","T-PERF","E-ACCEPT"}
    assert affected(["a","b"],[["a","b"],["b","a"]],["a"])=={"a","b"}
    assert reusable(m["context_A"],m["context_A"])
    assert not reusable(m["context_A"],m["context_B"])
    assert not reusable({}, {})
    a=speed(.02,.04,.14,.5)
    b=speed(.025,.04,.14,.5)
    assert a>=2>b
    assert abs(a-2.212421956)<1e-8
    assert abs(b-1.927348626)<1e-8
    print(json.dumps({"source_sha256":digest(raw),"affected":sorted(result),
                      "analytic_A_rad_s":a,"analytic_B_rad_s":b,
                      "reuse_allowed":False},indent=2))
if __name__=="__main__":
    main()
