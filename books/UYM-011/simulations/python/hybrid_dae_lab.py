"""UYM-011 chapter 9: analytic ODE, index-one residual and hybrid event.
Educational standard-library example, not a general DAE solver."""
import csv
import math
from pathlib import Path

J,B,TORQUE,THRESHOLD=.02,.04,.14,2.
def driven(t):
    return TORQUE/B*(-math.expm1(-B*t/J))
def event_time():
    if not 0<THRESHOLD<TORQUE/B:
        raise ValueError("threshold not reachable at finite positive time")
    return -J/B*math.log1p(-B*THRESHOLD/TORQUE)
def hybrid(t):
    te=event_time()
    return driven(t) if t<te else THRESHOLD*math.exp(-B*(t-te)/J)
def bisect(lo,hi,tol=1e-10):
    if driven(lo)>THRESHOLD or driven(hi)<THRESHOLD:
        raise ValueError("root not bracketed")
    while hi-lo>tol:
        mid=(lo+hi)/2
        if driven(mid)<THRESHOLD: lo=mid
        else: hi=mid
    return (lo+hi)/2
def exact_discrete(w,tau,h):
    a=math.exp(-B*h/J)
    return a*w+(-math.expm1(-B*h/J))/B*tau
def bus_residual(i,vbus,vs=4.,rs=.2):
    return vbus+rs*i-vs
def rigid_shaft(j1,j2,t1,t2):
    return ((t1+t2)/(j1+j2),(j2*t1-j1*t2)/(j1+j2))
def main():
    te=event_time()
    root=bisect(.42,.43)
    assert abs(root-te)<1e-10
    assert abs(hybrid(te)-2)<1e-12
    assert abs(hybrid(te+math.log(2)/2)-1)<1e-12
    assert abs(exact_discrete(0,TORQUE,.005)-driven(.005))<1e-12
    assert bus_residual(0,4)==0 and bus_residual(0,3)==-1
    assert abs(bus_residual(1,3.8))<1e-12
    alpha,lam=rigid_shaft(.005,.015,.12,-.02)
    assert abs(alpha-5)<1e-12 and abs(lam-.095)<1e-12
    assert abs((.12-lam)/.005-alpha)<1e-12
    assert abs((-.02+lam)/.015-alpha)<1e-12
    times=sorted({k*.005 for k in range(241)}|{te})
    with Path(__file__).with_name("hybrid_response.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f)
        writer.writerow(["time_s","omega_rad_s","torque_Nm","mode"])
        for t in times:
            writer.writerow([t,hybrid(t),TORQUE if t<te else 0,
                             "drive" if t<te else "coast"])
    print(f"event={te:.10f} s, grid_delay={.43-te:.10f} s, grid_speed={driven(.43):.8f} rad/s")
    print(f"bisection={root:.10f} s, shaft_acceleration={alpha}, shaft_torque={lam}")
if __name__=="__main__":
    main()
