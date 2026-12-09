"""Educational model only; not a machine safety validation."""
import math

def distance(v, tau, a, margin):
    if min(v, tau, margin) < 0 or a <= 0:
        raise ValueError("nonnegative v/tau/margin and positive a required")
    return v*tau + v*v/(2*a) + margin

def delay_limit(v, a, margin, separation):
    if v <= 0 or a <= 0 or min(margin, separation) < 0:
        raise ValueError("invalid bounds")
    return (separation-margin-v*v/(2*a))/v

def zero_failure_upper(n, alpha=.05):
    if n <= 0 or not 0 < alpha < 1:
        raise ValueError("invalid n or alpha")
    return -math.expm1(math.log(alpha)/n)

def main():
    nominal = distance(1.2,.08,2,.1)
    degraded = distance(1.2,.08,1,.1)
    worst = distance(1.3,.12,1.6,.1)
    limit = delay_limit(1.2,2,.1,.7)
    assert math.isclose(nominal,.556)
    assert math.isclose(degraded,.916)
    assert math.isclose(worst,.784125)
    assert math.isclose(limit,.2)
    assert nominal < .7 < min(degraded,worst)
    assert delay_limit(1.2,1,.1,.7) < 0
    assert math.isclose(zero_failure_upper(1000),.002991249545,rel_tol=1e-8)
    for label,val in [('nominal_m',nominal),('degraded_m',degraded),('worst_m',worst),('delay_limit_s',limit),('R_1000h',math.exp(-.01)),('p_upper',zero_failure_upper(1000))]:
        print(f"{label}={val:.9f}")

if __name__ == "__main__":
    main()
