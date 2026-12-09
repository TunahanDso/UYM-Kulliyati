"""Averaged boost CCM and synchronous buck converter tests; no switching ripple or hardware acceptance."""
import csv
import math
from pathlib import Path

VG,L,C=24.,100e-6,220e-6

def rhs(kind,x,d,r):
    i,v=x
    if kind=='buck': return ((d*VG-v)/L,(i-v/r)/C)
    return ((VG-(1-d)*v)/L,((1-d)*i-v/r)/C)

def rk4(kind,x,d,r,h):
    def add(x,k,a): return tuple(v+a*w for v,w in zip(x,k))
    a=rhs(kind,x,d,r); b=rhs(kind,add(x,a,h/2),d,r)
    c=rhs(kind,add(x,b,h/2),d,r); e=rhs(kind,add(x,c,h),d,r)
    return tuple(v+h*(w+2*y+2*z+q)/6 for v,w,y,z,q in zip(x,a,b,c,e))

def boost(h):
    r,d=10.,.4; v=VG/(1-d); i=v/(r*(1-d)); x=(i,v)
    slope=rhs('boost',x,.41,r)[1]; rows=[]
    for k in range(round(.04/h)+1):
        rows.append((k*h,*x))
        if k<round(.04/h): x=rk4('boost',x,.41,r,h)
    assert slope<0 and min(row[2] for row in rows)<v
    assert abs(rows[-1][2]-VG/.59)<.001
    assert min(row[1] for row in rows)>0
    return rows,slope

def buck(substeps,aw=True):
    ts=50e-6; kp,ki,kaw=.02,15.,300.; x=(6.,12.); integ=0.; rows=[]
    for k in range(2401):
        t=k*ts; r=2. if k<400 else 1.5
        ref=12. if k<800 or k>=1600 else (30. if k<1000 else 13.)
        e=ref-x[1]; raw=ref/VG+kp*e+integ; d=min(.85,max(.05,raw))
        rows.append((t,ref,r,*x,d,integ,raw))
        if k==2400: break
        integ+=ts*(ki*e+(kaw*(d-raw) if aw else 0.))
        for _ in range(substeps): x=rk4('buck',x,d,r,ts/substeps)
    assert all(.05<=row[5]<=.85 for row in rows)
    assert all(math.isfinite(row[3]) for row in rows)
    return rows

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    b1,slope=boost(10e-6); b2,_=boost(5e-6)
    err=max(abs(a[2]-b[2]) for a,b in zip(b1,b2[::2])); assert err<.001
    a=buck(5); b=buck(10); c=buck(10,False)
    err2=max(abs(x[4]-y[4]) for x,y in zip(a,b)); assert err2<.001
    assert abs(b[-1][4]-12)<.01
    assert max(abs(x[6]) for x in b)<max(abs(x[6]) for x in c)
    for name,header,rows in [('boost-step',('t_s','i_A','v_V'),b2),('buck-pi',('t_s','ref_V','load_ohm','i_A','v_V','duty','integrator','raw_duty'),b),('buck-no-aw',('t_s','ref_V','load_ohm','i_A','v_V','duty','integrator','raw_duty'),c)]:
        with (root/f'ch11-{name}.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.writer(f);w.writerow(header);w.writerows(rows)
    print('boost slope',slope,'min',min(x[2] for x in b2),'final',b2[-1][2],'refine',err)
    print('buck final',b[-1][4],'refine',err2,'integrator max AW/noAW',max(abs(x[6]) for x in b),max(abs(x[6]) for x in c))
    for k in (0,400,410,799,800,999,1000,1020,1100,1599,1600,1620,2000,2400): print('buck',k,b[k],c[k][4])
    print('PASS: inverse response, equilibrium, refinement, saturation, anti-windup')
if __name__=='__main__':main()
