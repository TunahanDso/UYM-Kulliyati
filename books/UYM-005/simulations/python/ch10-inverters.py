"""Ideal two-level inverter: sector dwell, centered duties and timer quantization."""
import csv
import math
import cmath
from pathlib import Path

VDC, N = 48., 2000
STATES = [(1,0,0),(1,1,0),(0,1,0),(0,1,1),(0,0,1),(1,0,1)]
a = cmath.exp(2j*math.pi/3)

def vector(s):
    return 2*VDC/3*(s[0]+a*s[1]+a*a*s[2])

def phases(z):
    return [z.real,(z/a).real,(z/(a*a)).real]

def synth(z):
    theta=cmath.phase(z)%(2*math.pi)
    k=min(5,int(theta/(math.pi/3)))
    gamma=theta-k*math.pi/3
    t1=math.sqrt(3)*abs(z)/VDC*math.sin(math.pi/3-gamma)
    t2=math.sqrt(3)*abs(z)/VDC*math.sin(gamma)
    t0=1-t1-t2
    if t0 < -1e-12: raise ValueError('outside linear hexagon')
    t0=max(0.,t0)
    s1,s2=STATES[k],STATES[(k+1)%6]
    d=[t0/2+t1*x+t2*y for x,y in zip(s1,s2)]
    p=phases(z); common=-(max(p)+min(p))/2
    centered=[.5+(x+common)/VDC for x in p]
    assert max(abs(x-y) for x,y in zip(d,centered))<1e-12
    # Adjacent active states differ in one leg; start with the one-high state.
    one,two,w1,w2=(s1,s2,t1,t2) if sum(s1)==1 else (s2,s1,t2,t1)
    seq=[((0,0,0),t0/4),(one,w1/2),(two,w2/2),((1,1,1),t0/2),(two,w2/2),(one,w1/2),((0,0,0),t0/4)]
    assert all(sum(x!=y for x,y in zip(u,v))==1 for (u,_),(v,_) in zip(seq,seq[1:]))
    assert abs(sum(t for _,t in seq)-1)<1e-12
    assert all(-1e-12<=x<=1+1e-12 for x in d)
    recon=sum(vector(s)*t for s,t in seq)
    exact=abs(recon-z)
    q=[round(x*N)/N for x in d]
    err=abs(vector(q)-z)
    assert exact<1e-10 and err<=VDC/N+1e-10
    return k+1,t1,t2,t0,*d,exact,err

def main():
    rows=[]
    for m in (0.,.25,.5,1/math.sqrt(3)):
        for j in range(720):
            theta=j*math.pi/360
            z=VDC*m*cmath.exp(1j*theta)
            rows.append((m,theta,*synth(z)))
    try: synth(VDC*.60*cmath.exp(1j*math.pi/6))
    except ValueError: pass
    else: raise AssertionError('invalid reference accepted')
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    with (root/'ch10-svpwm.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('phase_peak_over_Vdc','angle_rad','sector','T1_over_Ts','T2_over_Ts','T0_over_Ts','da','db','dc','exact_error_V','quantized_error_V'));w.writerows(rows)
    print('rows',len(rows),'max ideal error',max(r[-2] for r in rows),'max quantized error',max(r[-1] for r in rows))
    print('example',synth(24*cmath.exp(1j*math.pi/6)))
    print('SPWM line RMS',math.sqrt(3)*VDC/(2*math.sqrt(2)),'SVPWM line RMS',VDC/math.sqrt(2))
    print('PASS: dwell, duty equivalence, sequence adjacency, timer error and overmodulation rejection')
if __name__=='__main__':main()
