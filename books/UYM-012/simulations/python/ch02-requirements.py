"""UYM-012 chapter 2: illustrative requirements calculations."""
import math

def profile(d, v, a):
    if d < 0 or v <= 0 or a <= 0:
        raise ValueError("invalid motion bounds")
    if d < v*v/a:
        return "triangular", math.sqrt(a*d), 2*math.sqrt(d/a)
    return "trapezoidal", v, d/v+v/a

def load(a, m=8, friction=25, disturbance=15, p=.005, eta=.85,
         inertia=2e-5, loss=.01):
    force=m*a+friction+disturbance
    torque=force*p/(2*math.pi*eta)
    return force, torque, torque+inertia*2*math.pi*a/p+loss

def error_budget(rho):
    if abs(rho)>1:
        raise ValueError("invalid correlation")
    sigmas=[.010,.005,.007,.007,.003]
    return math.sqrt(sum(s*s for s in sigmas)+2*rho*sigmas[0]*sigmas[2])

def throughput(axis, other=3.2, availability=.90, yield_= .98):
    return 3600*availability*yield_/(axis+other)

if __name__=="__main__":
    kind, speed, duration=profile(.24,.2,1)
    assert kind=="trapezoidal" and math.isclose(duration,1.4)
    assert profile(.01,.2,1)==("triangular",.1,.2)
    assert math.isclose(profile(.04,.2,1)[2],.4)
    assert math.isclose(duration+.05+.20+.05,1.7)
    assert math.isclose(load(1)[0],48)
    assert math.isclose(load(2)[0],56)
    assert math.isclose(sum([.030,.015,.020,.020,.010]),.095)
    assert math.isclose(error_budget(0)**2,.000232)
    assert math.isclose(error_budget(.6)**2,.000316)
    assert math.isclose(error_budget(-.6)**2,.000148)
    assert math.isclose(throughput(2.4),567)
    assert math.isclose(throughput(1.8),635.04)
    print("motion",kind,speed,duration,"task",duration+.30)
    print("load",load(1), "exercise",load(2))
    print("sigma",[(r,error_budget(r)) for r in (-.6,0,.6)])
    print("throughput",throughput(2.4),throughput(1.8))
    print("max axis time",3600*.9*.98/650-3.2)
    print("required availability",650*(1.8+3.2)/(3600*.98))
