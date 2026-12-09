"""Traceability and numerical acceptance teaching model; not product approval."""
import json
from pathlib import Path
from math import isclose

def load():
    return json.loads((Path(__file__).resolve().parents[2]/"validation/ch05-requirements.json").read_text(encoding="utf-8"))

def trace(data):
    hazards=[h["id"] for h in data["hazards"]]
    rows=data["requirements"]
    ids=hazards+[r["id"] for r in rows]
    assert len(ids)==len(set(ids)), "duplicate ID"
    by_id={r["id"]:r for r in rows}
    tests=[r["test"] for r in rows]
    assert len(tests)==len(set(tests)), "duplicate test ID"
    for r in rows:
        assert all(r[k] for k in ("text","method","test","status"))
        seen={r["id"]}
        p=r["parent"]
        while p not in hazards:
            assert p in by_id, "missing parent"
            assert p not in seen, "cycle"
            seen.add(p)
            p=by_id[p]["parent"]
    assert all(any(r["parent"]==h for r in rows) for h in hazards)
    return len(rows),sum(r["status"]=="open" for r in rows)

def distance(v,tau,a,m):
    if min(v,tau,m)<0 or a<=0:
        raise ValueError("invalid bounds")
    return v*tau+v*v/(2*a)+m

def max_delay(d,v,a,m):
    if v<=0 or a<=0 or min(d,m)<0:
        raise ValueError("invalid bounds")
    return (d-m-v*v/(2*a))/v

def accepted_upper(y,u,limit):
    if u<0:
        raise ValueError("negative uncertainty")
    return y+u<=limit

def main():
    n,opened=trace(load())
    assert (n,opened)==(5,3)
    budget=sum([20,15,10,25,10])
    nominal=distance(1.2,budget/1000,2,.1)
    changed=distance(1.3,.12,1.6,.1)
    nominal_limit=max_delay(.7,1.2,2,.1)
    changed_limit=max_delay(.7,1.3,1.6,.1)
    assert isclose(nominal,.556) and isclose(changed,.784125)
    assert isclose(nominal_limit,.2)
    assert changed_limit<budget/1000
    assert not accepted_upper(.68,.025,.7)
    assert accepted_upper(.65,.025,.7)
    for error in ("missing","cycle"):
        bad=load()
        bad["requirements"][0]["parent"]="ABSENT" if error=="missing" else "SR-52"
        try:
            trace(bad)
        except AssertionError:
            pass
        else:
            raise AssertionError("invalid graph accepted")
    print(f"requirements={n}, open={opened}, model_only={n-opened}")
    print(f"budget_ms={budget}, nominal_m={nominal:.6f}, changed_m={changed:.6f}")
    print(f"nominal_limit_ms={nominal_limit*1000:.6f}, changed_limit_ms={changed_limit*1000:.6f}")
    print("Measurement decisions and negative traceability cases passed.")
    print("No product-level safety approval.")

if __name__=="__main__":
    main()
