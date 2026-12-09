"""Educational hazard register checks; structural consistency, not safety approval."""
import json
from pathlib import Path
from copy import deepcopy
from math import isclose

GUIDES={"NO","MORE","LESS","REVERSE","EARLY","LATE","AS_WELL_AS","OTHER_THAN","PART_OF"}

def unique(rows):
    out={r["id"]:r for r in rows}
    if len(out)!=len(rows): raise ValueError("duplicate ID")
    return out

def audit(d):
    h,n,a,s=(unique(d[k]) for k in ("hazards","nodes","actions","scenarios"))
    unique(d["rows"])
    for r in d["rows"]:
        if (r["node"] not in n or r["parameter"] not in n[r["node"]]["parameters"]
            or r["guide"] not in GUIDES or not r["hazards"]
            or any(x not in h for x in r["hazards"]) or r["action"] not in a
            or (r["requirement"] is not None and r["requirement"] not in d["requirements"])
            or (r["scenario"] is not None and r["scenario"] not in s)):
            raise ValueError("invalid link")
        if r["status"]=="closed" and (not r["requirement"] or not a[r["action"]]["evidence"]):
            raise ValueError("unsupported closure")
    for x in a.values():
        if x["status"]=="closed" and not x["evidence"]: raise ValueError("unsupported action closure")
    return len(h),len(n),len(d["rows"]),len(a),sum(r["requirement"] is None for r in d["rows"]),sum(r["status"]=="open" for r in a.values())

def distance(r):
    if r["a"]<=0 or min(r["v"],r["tau"],r["m"],r["D"])<0: raise ValueError("invalid bounds")
    return r["v"]*r["tau"]+r["v"]**2/(2*r["a"])+r["m"]

def main():
    d=json.loads((Path(__file__).resolve().parents[2]/"validation/ch13-hazard-register.json").read_text(encoding="utf-8"))
    assert audit(d)==(4,4,10,10,2,10)
    result={r["id"]:distance(r) for r in d["scenarios"]}
    assert isclose(result["nominal"],.556)
    assert isclose(result["combined"],.784125)
    assert result["mild_speed"]<.7 and result["mild_delay"]<.7<result["mild_both"]
    assert isclose(result["mild_both"]-result["mild_speed"]-result["mild_delay"]+result["nominal"],.006)
    for kind in ("duplicate","hazard","parameter","closure"):
        bad=deepcopy(d)
        if kind=="duplicate": bad["rows"].append(bad["rows"][0])
        if kind=="hazard": bad["rows"][0]["hazards"]=["H99"]
        if kind=="parameter": bad["rows"][0]["parameter"]="unknown"
        if kind=="closure": bad["rows"][0]["status"]="closed"
        try: audit(bad)
        except ValueError: print("Rejected",kind)
        else: raise AssertionError("invalid data accepted")
    for r in d["scenarios"]:
        value=result[r["id"]]
        print(f'{r["id"]}: d={value:.6f} margin={r["D"]-value:.6f}')
    print("Structural checks passed; no product approval.")

if __name__=="__main__": main()
