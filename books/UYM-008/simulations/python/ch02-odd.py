"""Illustrative ODD monitor; not a safety-certified controller."""
from enum import Enum
from math import isfinite, isclose

class State(Enum):
    IN = "IN"
    OUT = "OUT"
    UNKNOWN = "UNKNOWN"

def membership(value, error, lower, upper, age=0, max_age=.2,
               horizon=0, rate=0):
    xs=(value,error,lower,upper,age,max_age,horizon,rate)
    if not all(isinstance(x,(int,float)) and isfinite(x) for x in xs):
        return State.UNKNOWN
    if min(error,age,max_age,horizon,rate)<0 or lower>upper or age>max_age:
        return State.UNKNOWN
    radius=error+rate*(age+horizon)
    lo,hi=value-radius,value+radius
    if not all(isfinite(x) for x in (lo,hi)):
        return State.UNKNOWN
    if hi<lower or lo>upper:
        return State.OUT
    if lo>=lower and hi<=upper:
        return State.IN
    return State.UNKNOWN

def combine(*states):
    if State.OUT in states:
        return State.OUT
    if states and all(s is State.IN for s in states):
        return State.IN
    return State.UNKNOWN

def guard(boundary, position, error, speed, delay, decel, margin):
    xs=(boundary,position,error,speed,delay,decel,margin)
    if not all(isfinite(x) for x in xs) or min(error,speed,delay,margin)<0 or decel<=0:
        raise ValueError("invalid envelope")
    return boundary-position-error-speed*delay-speed**2/(2*decel)-margin

def main():
    assert membership(115,20,100,1000) is State.UNKNOWN
    assert membership(130,20,100,1000) is State.IN
    assert membership(70,20,100,1000) is State.OUT
    assert membership(120,20,100,1000) is State.IN
    assert membership(130,20,100,1000,age=.201) is State.UNKNOWN
    assert membership(130,20,100,1000,age=-.01) is State.UNKNOWN
    assert membership(float("nan"),20,100,1000) is State.UNKNOWN
    assert membership(160,10,100,1000,age=.2,horizon=1,rate=30) is State.IN
    assert membership(160,10,100,1000,age=.2,horizon=2,rate=30) is State.UNKNOWN
    assert combine(State.IN,State.UNKNOWN) is State.UNKNOWN
    assert combine(State.UNKNOWN,State.OUT) is State.OUT
    assert combine(State.IN,State.IN) is State.IN
    assert combine() is State.UNKNOWN
    g1=guard(20,17.6,.15,2,.35,1.5,.3)
    g2=guard(20,17.6,.15,2,.25,1.5,.3)
    assert isclose(g1,-1/12,abs_tol=1e-12)
    assert isclose(g2,7/60,abs_tol=1e-12)
    try:
        guard(20,17.6,.15,2,.35,0,.3)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid braking accepted")
    print(f"G at 350 ms: {g1:.6f} m; at 250 ms: {g2:.6f} m")
    print("PASS: 16 checks of ODD classification, age and guard")

if __name__=="__main__":
    main()
