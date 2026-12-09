"""Analytical R-01 check for the educational SysML example.
This is not a SysML parser or a physical test."""
import hashlib
import json
import math
from pathlib import Path

def speed(J,b,torque,deadline):
    if not all(math.isfinite(x) and x>0 for x in (J,b,torque,deadline)):
        raise ValueError("positive finite parameters required")
    return torque/b*(-math.expm1(-b*deadline/J))

def main():
    root=Path(__file__).parent
    mapping=json.loads((root/"trace.json").read_text(encoding="utf-8"))
    p=mapping["parameters"]
    predicted=speed(p["J_kg_m2"],p["b_Nm_s_rad"],p["torque_Nm"],p["deadline_s"])
    target=mapping["target_rad_s"]
    assert abs(predicted-mapping["recorded_prediction_rad_s"])<1e-8
    assert predicted<target
    assert speed(.012,.04,.1,.5)>=target
    model=(root/"ServoArchitecture.sysml").read_bytes()
    result={"requirement":mapping["requirement"],
            "verification":mapping["verification"],
            "model_sha256":hashlib.sha256(model).hexdigest(),
            "prediction_rad_s":predicted,"target_rad_s":target,
            "margin_rad_s":predicted-target,
            "analytic_verdict":"fail" if predicted<target else "pass",
            "sysml_parser_run":False,"physical_test_run":False}
    print(json.dumps(result,indent=2))
if __name__=="__main__":
    main()
