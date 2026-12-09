"""Ideal integral-slot winding phasors and three-phase MMF harmonics."""
import cmath
import csv
import math
from pathlib import Path

Q, P, M = 24, 2, 3  # slots, pole pairs, phases
QPP = Q // (2*P*M)
ALPHA = 2*math.pi*P/Q
ORDERS = tuple(range(1, 20, 2))
AXES = (0., 2*math.pi/3, 4*math.pi/3)


def factors(h, y):
    kd = sum(math.cos(h*(j-(QPP-1)/2)*ALPHA) for j in range(QPP))/QPP
    kp = math.sin(h*y*ALPHA/2)
    return kd, kp, kd*kp


def coil_phasor(h, y):
    # One electrical pole pair, equal-turn coils, centers symmetric in each belt.
    total=0j
    for pole in (0,1):
        for j in range(QPP):
            c=pole*math.pi+(j-(QPP-1)/2)*ALPHA
            a,b=c-y*ALPHA/2,c+y*ALPHA/2
            total+=(-1)**pole*(cmath.exp(1j*h*b)-cmath.exp(1j*h*a))
    return total/(4j*QPP)


def field(theta,t,y):
    return sum(factors(h,y)[2]/h*sum(math.cos(t-a)*math.cos(h*(theta-a)) for a in AXES) for h in ORDERS)


def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    rows=[]
    for y in (5,6):
        for h in ORDERS:
            kd,kp,kw=factors(h,y)
            assert abs(coil_phasor(h,y)-kw)<1e-12
            rows.append((y,h,kd,kp,kw,abs(kw/h),0 if h%3==0 else (1 if h%3==1 else -1)))
    with (root/'ch13-winding-factors.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('coil_span_slots','h','kd','kp','kw','relative_single_phase_mmf','direction'));w.writerows(rows)
    n=360; angles=[2*math.pi*j/n for j in range(n)]
    bases={h:[cmath.exp(-1j*h*x) for x in angles] for h in ORDERS}
    maxerr=0.; fields=[]
    for y in (5,6):
        for k in range(24):
            t=2*math.pi*k/24
            vals=[field(x,t,y) for x in angles]
            for h in ORDERS:
                actual=2*sum(v*b for v,b in zip(vals,bases[h]))/n
                direction=0 if h%3==0 else (1 if h%3==1 else -1)
                expected=0j if direction==0 else 1.5*factors(h,y)[2]/h*cmath.exp(-1j*direction*t)
                err=abs(actual-expected);maxerr=max(maxerr,err)
                assert err<1e-11
                fields.append((y,t,h,actual.real,actual.imag,abs(actual)))
    with (root/'ch13-field-harmonics.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('coil_span_slots','time_angle_rad','h','coefficient_real','coefficient_imag','amplitude'));w.writerows(fields)
    print('slots/pole/phase',QPP,'slot angle deg',math.degrees(ALPHA))
    for y in (5,6):
        print('span',y,'h1,5,7,11,13',[(h,round(factors(h,y)[2],12),round(abs(factors(h,y)[2]/h/factors(1,y)[2]),12)) for h in (1,5,7,11,13)])
    print('max complex harmonic error',maxerr,'factor rows',len(rows),'field rows',len(fields),'spatial samples',2*24*n)
    print('PASS: coil phasors, three-phase fundamental, harmonic directions and triplen cancellation')
if __name__=='__main__':main()
