"""Ideal PM synchronous machine dynamics and ideal six-step current torque."""
import csv
import math
from pathlib import Path
P,R,LD,LQ,PSI,J,B=4,.3,.0012,.002,.045,.008,.001

def torque(d,q): return 1.5*P*(PSI+(LD-LQ)*d)*q

def rhs(x,vd,vq,load):
    d,q,w=x[:3]; we=P*w; te=torque(d,q)
    return ((vd-R*d+we*LQ*q)/LD,(vq-R*q-we*(LD*d+PSI))/LQ,(te-B*w-load)/J,1.5*(vd*d+vq*q),1.5*R*(d*d+q*q),B*w*w,load*w)

def stored(x): return .75*(LD*x[0]**2+LQ*x[1]**2)+.5*J*x[2]**2

def run(h):
    d,q,w=-3.,5.,60.; vd=R*d-P*w*LQ*q;vq=R*q+P*w*(LD*d+PSI)
    load0=torque(d,q)-B*w; x=(d,q,w,0.,0.,0.,0.); e0=stored(x);rows=[];err=0
    n=round(.6/h); stride=round(.001/h)
    for k in range(n+1):
        load=load0 if k<round(.1/h) else load0+.35
        residual=x[3]-sum(x[4:])-(stored(x)-e0);err=max(err,abs(residual))
        if k%stride==0: rows.append((k*h,*x[:3],torque(*x[:2]),load,residual))
        if k==n: break
        def add(a,b,s): return tuple(u+s*v for u,v in zip(a,b))
        a=rhs(x,vd,vq,load);b=rhs(add(x,a,h/2),vd,vq,load);c=rhs(add(x,b,h/2),vd,vq,load);e=rhs(add(x,c,h),vd,vq,load)
        x=tuple(u+h*(a1+2*b1+2*c1+e1)/6 for u,a1,b1,c1,e1 in zip(x,a,b,c,e))
    assert err<1e-6
    assert abs(rows[90][3]-60)<1e-9 and rows[-1][3]<60
    return rows,err

def trap(a):
    # cos-centered 120 degree flat tops, linear transitions over 60 degrees
    x=abs((a+math.pi)%(2*math.pi)-math.pi)
    return 1. if x<=math.pi/3 else -1. if x>=2*math.pi/3 else 3-6*x/math.pi

def wave(n):
    rows=[]
    for k in range(n):
        a=2*math.pi*(k+.5)/n; phases=[a,a-2*math.pi/3,a+2*math.pi/3]
        sinus=[math.cos(t) for t in phases];tr=[trap(t) for t in phases]
        hi=max(range(3),key=lambda j:sinus[j]);lo=min(range(3),key=lambda j:sinus[j]);i=[0.]*3;i[hi]=5.;i[lo]=-5.
        ts=sum(e*c for e,c in zip(sinus,i));tt=sum(e*c for e,c in zip(tr,i))
        si=sum(e*5*e for e in sinus)
        assert abs(tt-10)<1e-12 and abs(si-7.5)<1e-12
        rows.append((a,*tr,*i,tt,ts,si))
    return rows

def main():
    a,e1=run(50e-6);b,e2=run(25e-6);diff=max(abs(x[3]-y[3]) for x,y in zip(a,b));assert diff<1e-5
    rows=wave(3600);ts=[x[-2] for x in rows];mean=math.fsum(ts)/len(ts)
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    for name,header,data in [('dq',('t_s','id_A','iq_A','omega_rad_s','torque_Nm','load_Nm','energy_residual_J'),b),('commutation',('angle_rad','ea_norm','eb_norm','ec_norm','ia_A','ib_A','ic_A','trap_power_over_Epk','sine_sixstep_power_over_Epk','sine_sine_power_over_Epk'),rows)]:
        with (root/f'ch16-{name}.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(header);w.writerows(data)
    print('initial',b[0],'final',b[-1],'max residual',max(e1,e2),'speed refinement',diff)
    print('sine six-step normalized power min/max/mean',min(ts),max(ts),mean,'ripple',(max(ts)-min(ts))/mean)
    print('PASS: dq equilibrium, load response, energy, refinement and ideal commutation')
if __name__=='__main__':main()
