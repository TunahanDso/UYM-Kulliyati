"""UYM-005: illustrative anhysteretic magnetic circuit, not material data."""
import csv
import math
from pathlib import Path

MU0 = 4*math.pi*1e-7
N, A, LC, MUR, BK = 100, 4e-4, 0.2, 2000, 1.2

def h_core(b):
    # Continuous odd piecewise-linear H(B), differential permeability changes at BK.
    a = abs(b)
    return math.copysign(min(a,BK)/(MU0*MUR)+max(0,a-BK)/(MU0*20),b)

def mmf(b,gap):
    return LC*h_core(b)+gap*b/MU0

def solve(i,gap):
    lo,hi = -10.0,10.0
    assert mmf(lo,gap) <= N*i <= mmf(hi,gap)
    for _ in range(80):
        mid=(lo+hi)/2
        if mmf(mid,gap)<N*i: lo=mid
        else: hi=mid
    return (lo+hi)/2

def stored(b,gap):
    a=abs(b); d=max(0,a-BK); c=min(a,BK)
    wc=c*c/(2*MU0*MUR)+BK*d/(MU0*MUR)+d*d/(2*MU0*20)
    return A*(LC*wc+gap*b*b/(2*MU0))

def run():
    root=Path(__file__).resolve().parents[1]/'data'
    root.mkdir(parents=True,exist_ok=True)
    rows=[]
    for gap in (0.0,0.0005,0.001):
        for k in range(401):
            i=k/20
            b=solve(i,gap); lam=N*A*b
            mu=MU0*(MUR if abs(b)<BK else 20)
            ld=N*N*A/(LC/mu+gap/MU0)
            assert abs(mmf(b,gap)-N*i)<1e-9
            assert abs(solve(-i,gap)+b)<1e-12
            rows.append((gap,i,b,lam,lam/i if i else ld,ld,stored(b,gap)))
        knee=mmf(BK,gap)/N
        # Independently integrate i d(lambda) in B domain, split at knee.
        b=solve(15,gap); cuts=[0,min(BK,b),b]
        integ=sum((mmf(a,gap)+mmf(c,gap))/2*A*(c-a) for a,c in zip(cuts,cuts[1:]))
        assert math.isclose(integ,stored(b,gap),rel_tol=1e-12,abs_tol=1e-12)
        print(f'gap={gap*1000:g} mm; knee={knee:.9f} A; B(15 A)={b:.9f} T; W={integ:.9f} J')
    assert solve(10,0.001)<solve(10,0)
    assert mmf(BK,0.001)>mmf(BK,0)
    assert len(rows)==1203
    with (root/'ch03-magnetic-sweep.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('gap_m','current_A','B_T','flux_linkage_Wb_turn','L_sec_H','L_diff_H','energy_J'));w.writerows(rows)
    print('PASS: MMF residual, symmetry, energy, gap and CSV sweep')

if __name__=='__main__': run()
