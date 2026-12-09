"""Deliberately small semantic validator: directed data ports only."""
import json
from pathlib import Path

UNITS={"angular_speed":{"rpm","rad/s"},"torque":{"Nm"},"energy":{"J"}}
CONVERSIONS={("rpm","rad/s"):"rpm_to_rad_s",("rad/s","rpm"):"rad_s_to_rpm"}
def validate(m):
    errors=[]
    components={}
    ports={}
    for c in m["components"]:
        if c["id"] in components: errors.append("duplicate component "+c["id"])
        components[c["id"]]=c
    for p in m["ports"]:
        if p["id"] in ports: errors.append("duplicate port "+p["id"])
        ports[p["id"]]=p
        if p["owner"] not in components: errors.append("unknown owner "+p["id"])
        if p["direction"] not in {"in","out"}: errors.append("direction "+p["id"])
        if p["unit"] not in UNITS.get(p["quantity"],set()): errors.append("unit "+p["id"])
        if not p["frame"]: errors.append("missing frame "+p["id"])
    for c in m["connections"]:
        a=ports.get(c["source"]); b=ports.get(c["target"])
        if a is None or b is None:
            errors.append("unknown endpoint"); continue
        if (a["direction"],b["direction"])!=("out","in"): errors.append("direction mismatch")
        if a["quantity"]!=b["quantity"]: errors.append("quantity mismatch"); continue
        if a["frame"]!=b["frame"]: errors.append("frame mismatch")
        if a["unit"]!=b["unit"]:
            expected=CONVERSIONS.get((a["unit"],b["unit"]))
            if expected is None or c.get("conversion")!=expected: errors.append("missing unit conversion")
        elif c.get("conversion") is not None: errors.append("unexpected conversion")
    return errors
if __name__=="__main__":
    import copy
    m=json.loads(Path(__file__).with_name("servo_model.json").read_text(encoding="utf8"))
    assert not validate(m),validate(m)
    broken=copy.deepcopy(m); broken["connections"][0].pop("conversion")
    assert "missing unit conversion" in validate(broken)
    broken=copy.deepcopy(m); broken["ports"][1].update(quantity="energy",unit="J")
    assert "quantity mismatch" in validate(broken)
    broken=copy.deepcopy(m); broken["ports"][1]["frame"]="load_shaft"
    assert "frame mismatch" in validate(broken)
    print("4 semantic checks passed")
