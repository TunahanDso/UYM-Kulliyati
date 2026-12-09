"""Stationary-boundary robust speed envelope; synthetic educational model."""
import json, math
from pathlib import Path
def distance(v,a,tau,m):
    if not all(math.isfinite(x) for x in (v,a,tau,m)) or min(v,tau,m)<0 or a<=0: raise ValueError("invalid envelope")
    return v*tau+v*v/(2*a)+m
def limit(D,m,a,tau):
    if not all(math.isfinite(x) for x in (D,m,a,tau)) or D<m or min(m,tau)<0 or a<=0: raise ValueError("invalid envelope")
    if D==m: return 0.
    return 2*a*(D-m)/(math.sqrt((a*tau)**2+2*a*(D-m))+a*tau)
def main():
    root=Path(__file__).resolve().parents[2]/"validation"
    d=json.loads((root/"ch19-safe-envelope.json").read_text(encoding="utf-8"))
    r=json.loads((root/"ch05-requirements.json").read_text(encoding="utf-8"))
    s=json.loads((root/"ch17-stpa.json").read_text(encoding="utf-8"))
    assert set(d["trace"]["requirements"])<={x["id"] for x in r["requirements"]}
    assert set(d["trace"]["constraints"])<={x["id"] for x in s["constraints"]}
    assert set(d["trace"]["hazards"])<=set(s["hazards"])
    D,m=d["D"],d["margin"]; step=d["speed_step"]
    for mode in d["modes"]:
        a,tau=mode["a"],mode["tau"]; v=limit(D,m,a,tau)
        cap=math.floor(min(d["nominal_limit"],v)/step+1e-12)*step
        assert math.isclose(distance(v,a,tau,m),D,abs_tol=1e-12)
        assert distance(cap,a,tau,m)<=D+1e-12
        print(mode["id"],f"limit={v:.9f} cap={cap:.2f} d_cap={distance(cap,a,tau,m):.6f} d_entry={distance(1.2,a,tau,m):.6f}")
        for speed in (0,.85,1.05,1.2):
            print("entry",speed,"inside",distance(speed,a,tau,m)<=D+1e-12)
    assert math.isclose(distance(1.2,1.2,.12,.1),.844)
    assert math.isclose(distance(1.2,.8,.16,.1),1.192)
    assert limit(.1,.1,2,0)==0
    for args in ((.09,.1,2,.08),(.7,.1,0,.08)):
        try: limit(*args)
        except ValueError: pass
        else: raise AssertionError("invalid envelope accepted")
    print("Checks passed; not physical safety evidence.")
if __name__=="__main__": main()
