"""UYM-014 ch01: deterministic, ideal signal/measurement model."""
from math import cos, pi, sqrt, floor, isclose
from statistics import fmean

def rms(xs):
    return sqrt(fmean(x*x for x in xs))

def adc_midpoint(v, full_scale=3.3, bits=12):
    if not 0 <= v < full_scale:
        raise ValueError("ADC saturation / outside model")
    step = full_scale / (2**bits)
    return (floor(v / step) + 0.5) * step

def main():
    fs, n = 200, 200
    q = [3 + 4*cos(2*pi*20*i/fs) for i in range(n)]
    qac = [x - fmean(q) for x in q]
    assert isclose(fmean(q), 3, abs_tol=1e-12)
    assert isclose(rms(q), sqrt(17), abs_tol=1e-12)
    assert isclose(rms(qac), sqrt(8), abs_tol=1e-12)
    recovered = [(adc_midpoint(1.65+0.1*x)-1.65)/0.1 for x in q]
    err = max(abs(a-b) for a,b in zip(q,recovered))
    bound = 3.3/(4096*2*0.1)
    assert err <= bound + 1e-12
    alias_error = max(abs(cos(2*pi*20*i/100)-cos(2*pi*80*i/100)) for i in range(100))
    assert alias_error < 1e-12
    for v in (-0.01, 3.3):
        try:
            adc_midpoint(v)
        except ValueError:
            pass
        else:
            raise AssertionError("missing saturation guard")
    print(f"mean={fmean(q):.9f}; rms={rms(q):.9f}; ac_rms={rms(qac):.9f}")
    print(f"ADC max error={err:.9f}; bound={bound:.9f}; alias error={alias_error:.3e}")
    print("All model assertions passed.")

if __name__ == "__main__":
    main()
