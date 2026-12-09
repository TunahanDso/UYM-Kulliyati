"""Synthetic interface budget and message contract lab; standard library."""
import math
import json
from pathlib import Path

def bandwidth(payload, overhead, rate):
    return 8*(payload+overhead)*rate

def temperature(t, ambient, initial, loss, resistance, capacity):
    equilibrium=ambient+loss*resistance
    return equilibrium+(initial-equilibrium)*math.exp(-t/(resistance*capacity))

def validate_message(msg, spec, now_ms):
    if not isinstance(msg,dict):
        return False
    if any(msg.get(k)!=spec[k] for k in ("asset","schema","unit","frame")):
        return False
    if msg.get("quality")!="valid":
        return False
    value=msg.get("value")
    stamp=msg.get("source_ms")
    if any(type(v) not in (int,float) or not math.isfinite(v) for v in (value,stamp,now_ms)):
        return False
    age=now_ms-stamp
    return (0<=age<=spec["max_age_ms"] and
            spec["min_value"]<=value<=spec["max_value"])

def main():
    doc=json.loads(Path(__file__).with_name("interface_contract.json").read_text(encoding="utf-8"))
    spec=doc["contract"]; msg=doc["example"]
    assert validate_message(msg,spec,1000)
    assert not validate_message({**msg,"unit":"rpm"},spec,1000)
    assert not validate_message({**msg,"value":float("nan")},spec,1000)
    assert not validate_message(msg,spec,1011)
    assert not validate_message({**msg,"schema":2},spec,1000)
    assert not validate_message({**msg,"source_ms":1001},spec,1000)
    assert not validate_message({**msg,"quality":"invalid"},spec,1000)
    rate=bandwidth(64,36,200)+bandwidth(128,36,20)
    assert rate==186240
    theta=2*math.pi/4096
    result={"power_W":62,"power_with_margin_W":77.5,
            "bus_current_A":77.5/24,"bitrate_bps":rate,
            "encoder_speed_error_bound_rad_s":theta/.005,
            "temperature_80s_C":temperature(80,25,25,8,4,20)}
    assert abs(result["temperature_80s_C"]-45.22785788)<1e-7
    print(json.dumps(result,indent=2))
if __name__=="__main__":
    main()
