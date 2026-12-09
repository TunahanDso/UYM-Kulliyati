"""Sampled dq PI current control with voltage circle and back-calculation."""
import math
import csv
from pathlib import Path
R,LD,LQ,PSI,P=.3,.0012,.002,.045,4
TS,WC=1e-4,1000.
KP=(LD*WC,LQ*WC); KI=R*WC
VBASE=48/math.sqrt(3)

def run(mode,sub):
    i=[0.,0.]; z=[0.,0.]; rows=[]; sat=0; maxd=0.; err=0.; peak=0.; recovery=None
    dt=TS/sub
    for k in range(3000):
        t=k*TS; w=240. if k<1000 else 520. if k<2000 else 240.
        vlim=VBASE if k<1000 or k>=2000 else 18.
        ref=(0., 0. if k<100 else 5. if k<1000 else 12. if k<2000 else 3.)
        e=[ref[j]-i[j] for j in range(2)]
        ff=(-w*LQ*i[1],w*(LD*i[0]+PSI)) if mode!='noff' else (0.,0.)
        raw=[KP[j]*e[j]+z[j]+ff[j] for j in range(2)]
        scale=min(1.,vlim/max(math.hypot(*raw),1e-30)); v=[x*scale for x in raw]
        assert math.hypot(*v)<=vlim+1e-10
        sat+=scale<1
        for j in range(2):z[j]+=TS*(KI*e[j]+(WC*(v[j]-raw[j]) if mode=='aw' else 0.))
        if 100<=k<1000:maxd=max(maxd,abs(i[0]))
        if k>=2000:
            peak=max(peak,abs(i[1]-3));err+=TS*abs(i[1]-3)
            if abs(i[1]-3)>.15 or abs(i[0])>.15:recovery=t-.2+TS
        if k%10==0:rows.append((t,w,ref[1],*i,*v,math.hypot(*raw),vlim,*z))
        def rhs(a):return ((v[0]-R*a[0]+w*LQ*a[1])/LD,(v[1]-R*a[1]-w*(LD*a[0]+PSI))/LQ)
        def add(a,b,s):return [x+s*y for x,y in zip(a,b)]
        for _ in range(sub):
            a=rhs(i);b=rhs(add(i,a,dt/2));c=rhs(add(i,b,dt/2));d=rhs(add(i,c,dt));i=[x+dt*(aa+2*bb+2*cc+dd)/6 for x,aa,bb,cc,dd in zip(i,a,b,c,d)]
    assert max(abs(i[0]),abs(i[1]-3))<.15 if mode=='aw' else True
    return rows,(sat,maxd,err,peak,recovery,i)

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    stats={}
    for mode in ('aw','noaw','noff'):
        a,_=run(mode,4);b,s=run(mode,8);stats[mode]=s
        diff=max(abs(x[j]-y[j]) for x,y in zip(a,b) for j in (3,4));assert diff<1e-5
        with (root/f'ch20-{mode}.csv').open('w',newline='') as f:
            wr=csv.writer(f);wr.writerow(('t_s','omega_e_rad_s','iq_ref_A','id_A','iq_A','vd_V','vq_V','raw_norm_V','limit_V','zd_V','zq_V'));wr.writerows(b)
        print(mode,s,'refinement',diff)
    assert stats['aw'][2]<stats['noaw'][2]
    assert stats['aw'][1]<stats['noff'][1]
    print('PASS: voltage bound, tracking, anti-windup comparison, decoupling and refinement')
if __name__=='__main__':main()
