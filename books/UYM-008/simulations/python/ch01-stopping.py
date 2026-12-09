"""UYM-008: illustrative stopping envelope, not a safety-certified controller."""
import math

def required(v, tau, a, margin):
    if not all(math.isfinite(x) for x in (v,tau,a,margin)) or min(v,tau,margin)<0 or a<=0:
        raise ValueError("invalid model domain")
    return v*tau+v*v/(2*a)+margin

def speed_limit(d,tau,a,margin):
    required(0,tau,a,margin)
    if not math.isfinite(d) or d<0:
        raise ValueError("invalid clearance")
    if d<margin:
        return None
    s=2*a*(d-margin)
    root=math.sqrt((a*tau)**2+s)
    return s/(root+a*tau) if s>0 else 0.0

def integrated(v,tau,a,margin,dt=0.001):
    required(v,tau,a,margin)
    if dt<=0 or not math.isfinite(dt):
        raise ValueError("invalid step")
    x=v*tau+margin
    while v>1e-12:
        h=min(dt,v/a)
        nxt=max(0,v-a*h)
        x+=(v+nxt)*h/2
        v=nxt
    return x

def main():
    d,v,tau,a,m=2.,2.,.25,1.5,.3
    r=required(v,tau,a,m)
    lim=speed_limit(d,tau,a,m)
    assert math.isclose(r, 2.1333333333333333)
    assert math.isclose(required(lim,tau,a,m),d,abs_tol=1e-10)
    assert math.isclose(integrated(v,tau,a,m),r,abs_tol=1e-9)
    assert required(0,tau,a,m)==m
    assert math.isclose(required(v,0,a,m),v*v/(2*a)+m)
    assert speed_limit(.2,tau,a,m) is None
    assert speed_limit(m,tau,a,m)==0
    try:
        required(v,tau,0,m)
    except ValueError:
        pass
    else:
        raise AssertionError("zero braking accepted")
    print(f"required={r:.6f} m; speed limit={lim:.6f} m/s")
    print("PASS: analytic, integration, inverse and boundary checks")

if __name__=="__main__":
    main()
