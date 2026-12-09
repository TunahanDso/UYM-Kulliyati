"""Ideal rectifiers, finite-source-resistance capacitor input and DC-link energy."""
import csv
import math
from pathlib import Path

F, VRMS, RS, R, C = 50., 48., 1., 30., .0022
T = 1/F


def capacitor_bridge(n):
    h=T/n; v=0.; rows=[]
    def rates(t,v):
        s=math.sqrt(2)*VRMS*math.sin(2*math.pi*F*t)
        i=max(0.,(abs(s)-v)/RS)
        return (i-v/R)/C, math.copysign(i,s), s
    for k in range(80*n):
        t=k*h
        a,_,_=rates(t,v)
        vm=v+a*h/2
        b,ig,vg=rates(t+h/2,vm)
        if k>=79*n: rows.append((t+h/2-79*T,vg,ig,vm))
        v+=h*b
    avg=lambda seq: math.fsum(seq)/n
    rms=math.sqrt(avg(i*i for _,_,i,_ in rows))
    pin=avg(s*i for _,s,i,_ in rows)
    pout=avg(u*u/R for _,_,_,u in rows)
    loss=RS*rms*rms
    p_f=pin/(VRMS*rms)
    i1s=2*avg(i*math.sin(2*math.pi*F*t) for t,_,i,_ in rows)
    i1c=2*avg(i*math.cos(2*math.pi*F*t) for t,_,i,_ in rows)
    i1=math.hypot(i1s,i1c)/math.sqrt(2)
    thd=math.sqrt(max(0.,rms*rms-i1*i1))/i1
    assert abs(pin-pout-loss)/pin<.002
    return rows,(avg(u for _,_,_,u in rows),max(u for _,_,_,u in rows)-min(u for _,_,_,u in rows),rms,p_f,thd,pin,pout,loss)


def main():
    n=12000
    angles=[2*math.pi*(k+.5)/n for k in range(n)]
    vph=[math.sqrt(2)*VRMS*math.sin(a) for a in angles]
    dc3=[]
    for a in angles:
        vs=[math.sqrt(2)*VRMS*math.sin(a+j*2*math.pi/3) for j in range(3)]
        dc3.append(max(vs)-min(vs))
    assert math.isclose(math.fsum(map(abs,vph))/n,2*math.sqrt(2)*VRMS/math.pi,rel_tol=1e-7)
    assert math.isclose(math.fsum(dc3)/n,3*math.sqrt(6)*VRMS/math.pi,rel_tol=1e-7)
    coarse, a=capacitor_bridge(2000); fine,b=capacitor_bridge(4000)
    assert max(abs(x-y)/max(abs(y),1e-12) for x,y in zip(a,b))<.005
    # Ideal sinusoidal PFC: bus energy E=E0-P*sin(2*w*t)/(2*w).
    P, V0, CB=120., 80., .0022
    w=2*math.pi*F
    e0=CB*V0**2/2
    eamp=P/(2*w)
    assert e0>eamp
    vhi=math.sqrt(2*(e0+eamp)/CB); vlo=math.sqrt(2*(e0-eamp)/CB)
    # Regeneration adds energy to an isolated capacitor; no sink.
    vregen=math.sqrt(V0**2+2*2/CB)
    assert math.isclose(CB*(vregen**2-V0**2)/2,2,rel_tol=1e-12)
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    with (root/'ch09-capacitor-bridge.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.writer(f);wr.writerow(('t_s','grid_V','grid_A','bus_V'));wr.writerows(fine)
    print('bridge averages',math.fsum(map(abs,vph))/n,math.fsum(dc3)/n)
    print('coarse',a,'fine',b)
    print('max refinement error',max(abs(x-y)/max(abs(y),1e-12) for x,y in zip(a,b)))
    print('PFC Vmin,Vmax,Vpp',vlo,vhi,vhi-vlo,'regen V',vregen)
    print('PASS: rectifier averages, power balance, refinement and bus energy')
if __name__=='__main__':main()
