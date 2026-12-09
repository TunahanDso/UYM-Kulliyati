"""UYM-005 chapter 02: reproducible AC power and harmonic audit.
Standard library only. Synthetic waveforms; no hardware measurements.
"""
import csv
import math
from pathlib import Path

N = 4096
F = 50.0
TAU = 2 * math.pi
ROOT = Path(__file__).resolve().parents[1] / "data"


def mean(xs):
    return math.fsum(xs) / len(xs)


def rms(xs):
    return math.sqrt(mean([x*x for x in xs]))


def harmonic(xs, h):
    angles = [TAU*h*k/len(xs) for k in range(len(xs))]
    a = 2*mean([x*math.cos(t) for x, t in zip(xs, angles)])
    b = 2*mean([x*math.sin(t) for x, t in zip(xs, angles)])
    return math.hypot(a, b)/math.sqrt(2)


def close(actual, expected, atol=1e-9):
    assert math.isclose(actual, expected, rel_tol=1e-9, abs_tol=atol), (actual, expected)


def main():
    angles = [TAU*k/N for k in range(N)]
    v = [math.sqrt(2)*48*math.cos(t) for t in angles]
    i = [math.sqrt(2)*(10*math.cos(t-math.pi/6)+4*math.cos(3*t)+3*math.cos(5*t)) for t in angles]
    p = [a*b for a,b in zip(v,i)]
    hs = [harmonic(i,h) for h in range(1,16)]
    thd = math.sqrt(sum(x*x for x in hs[1:]))/hs[0]
    pf = mean(p)/(rms(v)*rms(i))
    close(rms(v),48)
    close(rms(i),math.sqrt(125))
    close(mean(p),480*math.cos(math.pi/6))
    close(thd,0.5)
    close(pf,math.cos(math.pi/6)/math.sqrt(1.25))
    close(hs[0],10)
    close(hs[2],4)
    close(hs[4],3)
    close(sum(h*h for h in hs),rms(i)**2)
    # A DC component contributes to RMS, not THD.
    dc = [x+2 for x in i]
    close(mean(dc),2)
    close(rms(dc)**2,129)
    close(harmonic(dc,1),10)
    # A voltage harmonic contributes real power at the same frequency.
    vh = [x+math.sqrt(2)*6*math.cos(5*t) for x,t in zip(v,angles)]
    close(mean([a*b for a,b in zip(vh,i)]),mean(p)+18)
    # Balanced three phase, phase RMS 48/sqrt(3), line RMS current 12.
    phi = math.acos(0.8)
    def three_power(t):
        return sum(2*(48/math.sqrt(3))*12*math.cos(t+d)*math.cos(t+d-phi)
                   for d in (0,-TAU/3,TAU/3))
    p3 = [three_power(t) for t in angles]
    expected = math.sqrt(3)*48*12*0.8
    close(max(p3),expected)
    close(min(p3),expected)
    # Finite Fourier series for a bipolar square wave; Parseval check.
    odd = list(range(1,32,2))
    coeffs = [4*24/(math.pi*h*math.sqrt(2)) for h in odd]
    wave = [sum(math.sqrt(2)*a*math.sin(h*t) for a,h in zip(coeffs,odd)) for t in angles]
    close(rms(wave)**2,sum(a*a for a in coeffs))
    thd_square = math.sqrt(sum(a*a for a in coeffs[1:]))/coeffs[0]
    assert thd_square < math.sqrt(math.pi**2/8-1)
    # 7 kHz cosine sampled at 10 kHz is identical to 3 kHz cosine.
    err = max(abs(math.cos(TAU*7000*k/10000)-math.cos(TAU*3000*k/10000))
              for k in range(100))
    assert err < 1e-10
    ROOT.mkdir(parents=True,exist_ok=True)
    with (ROOT/"ch02-waveforms.csv").open("w",newline="",encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(("t_s","voltage_V","current_A","power_W","balanced_total_W"))
        w.writerows((k/(N*F),v[k],i[k],p[k],p3[k]) for k in range(N))
    with (ROOT/"ch02-harmonics.csv").open("w",newline="",encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(("order","current_rms_A"))
        w.writerows(enumerate(hs,1))
    print(f"Irms={rms(i):.9f} A, P={mean(p):.9f} W, PF={pf:.9f}, THD={thd:.9f}")
    print(f"3phase P={mean(p3):.9f} W, ripple={max(p3)-min(p3):.3e} W")
    print(f"square finite THD={thd_square:.9f}, alias error={err:.3e}")
    print("PASS: AC power, Parseval, harmonics, DC, three-phase, alias")


if __name__ == "__main__":
    main()
