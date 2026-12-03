#!/usr/bin/env python3
"""Robust Routh bound, deterministic parameter sweep and sensitivity plots."""
import csv
import math
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]/"data"


def run(m,b,k,dt=.005,trace=False):
    q=v=integ=0.
    peak=force=0.
    last_out=-1
    n,sw=round(12/dt),round(2/dt)
    rows=[]
    for i in range(n+1):
        u=-46*q-7*v+integ
        peak=max(peak,q)
        force=max(force,abs(u))
        if i>=sw and abs(q-1)>.02:
            last_out=i
        if trace and i%round(.01/dt)==0:
            rows.append((i*dt,q))
        if i==n:
            break
        d=-4. if i>=sw else 0.
        def derivative(q,v,integ):
            return v,(-46*q-7*v+integ+d-b*v-k*q)/m,64*(1-q)
        a=derivative(q,v,integ)
        c=derivative(q+dt*a[0]/2,v+dt*a[1]/2,integ+dt*a[2]/2)
        e=derivative(q+dt*c[0]/2,v+dt*c[1]/2,integ+dt*c[2]/2)
        g=derivative(q+dt*e[0],v+dt*e[1],integ+dt*e[2])
        q+=dt*(a[0]+2*c[0]+2*e[0]+g[0])/6
        v+=dt*(a[1]+2*c[1]+2*e[1]+g[1])/6
        integ+=dt*(a[2]+2*c[2]+2*e[2]+g[2])/6
    assert last_out<n and abs(q-1)<1e-5 and abs(v)<1e-5
    assert abs((-46*q-7*v+integ)-(k+4))<1e-5
    return (m,b,k,peak,force,max(0,(last_out+1-sw)*dt)),rows


def cases():
    yield 1.,3.,2.
    for m in (.7,1.5):
        for b in (1.,5.):
            for k in (1.,4.):
                yield m,b,k
    seed=2603
    def rand():
        nonlocal seed
        seed=(1664525*seed+1013904223)&0xffffffff
        return (seed+.5)/4294967296
    for _ in range(512):
        yield .7+.8*rand(),1+4*rand(),1+3*rand()


def write(name,header,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    assert 8*47-64*1.5==280
    samples=[run(*c)[0] for c in cases()]
    assert len(samples)==521
    assert min((b+7)*(k+46)-64*m for m,b,k,*_ in samples)>=280
    slow=max(samples,key=lambda r:r[5])
    force=max(samples,key=lambda r:r[4])
    peak=max(r[3] for r in samples)
    assert abs(slow[5]-1.34)<1e-12
    assert abs(force[4]-9.118796858056228)<1e-8
    assert abs(peak-1.000134829834437)<1e-8
    assert sum(r[4]>6 for r in samples)==492
    for row in (slow,force):
        fine,_=run(*row[:3],dt=.0025)
        assert abs(fine[5]-row[5])<=.01 and abs(fine[4]-row[4])<.001
    write("ch26_sweep.csv",("mass","damping","stiffness","peak_q","peak_force","settle_s"),samples)
    traces=[run(*r[:3],trace=True)[1] for r in (samples[0],slow,force)]
    write("ch26_response.csv",("time_s","nominal","slowest","max_force"),
          [(a[0],a[1],b[1],c[1]) for a,b,c in zip(*traces)])
    freq=[]
    for i in range(401):
        w=10**(-2+4*i/400)
        s=1j*w
        S=(s+1)/(s+3)
        T=2/(s+3)
        assert abs(S+T-1)<1e-12
        freq.append((w,abs(S),abs(T),.4*abs(T)))
    assert .4*2/3<1
    write("ch26_frequency.csv",("omega","s_mag","t_mag","weighted_t"),freq)
    print("Chapter 26: robust Routh bound, 521 samples, refinement and sensitivity passed",
          "nominal",samples[0],"slowest",slow,"max force",force,"over6",492)


if __name__=="__main__":
    main()
