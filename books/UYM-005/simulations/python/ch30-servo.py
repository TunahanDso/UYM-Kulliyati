"""Synthetic rigid ball-screw servo, sampled dq current loop and position PD.
Ideal bidirectional stiff DC source; no hardware or safety acceptance.
"""
import math,csv
from pathlib import Path
LEAD=.02; K=LEAD/(2*math.pi); JR=.0002; BR=.0001
M0=20.; BL=30.; F0=20.; P=4; PSI=.025; KT=1.5*P*PSI
R=.3; L=.001; IMAX=8.; TS=.0001; T=1.6
J0=JR+M0*K*K; B0=BR+BL*K*K
WC=2*math.pi*500; WP=70.; ZETA=.9

def ref(t):
    if .6<=t<.8:return .15,0.,0.
    if t>=1.4:return 0.,0.,0.
    sign=1 if t<.6 else -1; u=(t if sign==1 else t-.8)/.6
    s=10*u**3-15*u**4+6*u**5
    return (.15*s if sign==1 else .15*(1-s)),sign*.15/.6*(30*u*u-60*u**3+30*u**4),sign*.15/.6**2*(60*u-180*u*u+120*u**3)

def run(stress,sub):
    mass=25. if stress else M0; bus=36. if stress else 48.; j=JR+mass*K*K; b=B0
    # Prebalanced initial load, no start-up transient.
    iq0=K*F0/KT; x=[0.,0.,0.,iq0,0.,0.,0.,0.,0.,0.]; zd=0.; zq=R*iq0
    vlim=bus/math.sqrt(3); h=TS/sub; peakerr=pk_i=pk_v=pk_w=0.; sat=0; rows=[]; residual=0.; hold=0.
    e0=.75*L*iq0*iq0
    for n in range(round(T/TS)+1):
        t=n*TS; pos,wm,id,iq,ein,cu,vis,load,regen,draw=x; xr,vr,ar=ref(t)
        err=xr-K*pos; peakerr=max(peakerr,abs(err));pk_i=max(pk_i,math.hypot(id,iq));pk_w=max(pk_w,abs(wm))
        if .79<=t<.8 or 1.59<=t<=1.6:hold=max(hold,abs(err))
        res=ein-cu-vis-load-.5*j*wm*wm-.75*L*(id*id+iq*iq)+e0;residual=max(residual,abs(res))
        if n%100==0:rows.append((t,xr,K*pos,err,wm,id,iq,ein,cu,vis,load,regen,draw))
        if n==round(T/TS):break
        force=F0+(15. if stress and .25<=t<.35 else 0.)
        tq=J0*(ar/K+2*ZETA*WP*(vr/K-wm)+WP*WP*(xr/K-pos))+B0*wm+K*F0
        iqref=max(-IMAX,min(IMAX,tq/KT));ed=-id;eq=iqref-iq;we=P*wm
        vd=L*WC*ed+zd-we*L*iq;vq=L*WC*eq+zq+we*(L*id+PSI)
        scale=min(1.,vlim/max(math.hypot(vd,vq),1e-15));ud=vd*scale;uq=vq*scale
        sat+=scale<1.;pk_v=max(pk_v,math.hypot(ud,uq))
        zd+=TS*(R*WC*ed+WC*(ud-vd));zq+=TS*(R*WC*eq+WC*(uq-vq))
        def rhs(y):
            p,w,d,q,*_=y;pe=1.5*(ud*d+uq*q);pc=1.5*R*(d*d+q*q);pv=b*w*w;pl=K*force*w
            return [w,(KT*q-b*w-K*force)/j,(ud-R*d+P*w*L*q)/L,(uq-R*q-P*w*(L*d+PSI))/L,pe,pc,pv,pl,max(0.,-pe),max(0.,pe)]
        def add(y,a,s):return [u+s*v for u,v in zip(y,a)]
        for _ in range(sub):
            a=rhs(x);bb=rhs(add(x,a,h/2));c=rhs(add(x,bb,h/2));d=rhs(add(x,c,h));x=[u+h*(aa+2*b2+2*cc+dd)/6 for u,aa,b2,cc,dd in zip(x,a,bb,c,d)]
    stats=dict(peak_error_m=peakerr,hold_error_m=hold,peak_current_A=pk_i,peak_voltage_V=pk_v,peak_speed_rad_s=pk_w,saturated_samples=sat,net_J=x[4],copper_J=x[5],viscous_J=x[6],load_J=x[7],regen_J=x[8],draw_J=x[9],energy_residual_J=residual)
    assert residual<1e-6 and abs(x[4]-(x[9]-x[8]))<1e-8
    assert pk_i<=IMAX+.2 and pk_v<=vlim+1e-10
    assert peakerr<(.0005 if stress else .0001) and hold<.00002
    return stats,rows

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    for stress in (False,True):
        a,_=run(stress,2);b,rows=run(stress,4)
        diff=abs(a['peak_error_m']-b['peak_error_m']);assert diff<1e-7
        print('stress',stress,b,'refinement_m',diff)
        with (root/f'ch30-servo-{int(stress)}.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(('t_s','ref_m','actual_m','error_m','motor_rad_s','id_A','iq_A','net_J','copper_J','viscous_J','load_J','regen_J','draw_J'));w.writerows(rows)
    print('PASS: tracking, hold, current/voltage, energy closure, step refinement')
if __name__=='__main__':main()
