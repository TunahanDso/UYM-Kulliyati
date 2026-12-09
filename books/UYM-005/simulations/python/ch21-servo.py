"""Cascaded sampled PMSM servo; synthetic rigid load and quintic trajectory."""
import math,csv
from pathlib import Path
R,LD,LQ,PSI,P,J,B=.3,.0012,.002,.045,4,.008,.002
KT=1.5*P*PSI
TS=1e-4; N=14000; WC=1000.; WS=40.; ZETA=.9; KP=2*ZETA*WS*J-B; KI=J*WS**2
V=48/math.sqrt(3); IMAX=8.; WMAX=80.; KPOS=12.

def profile(t,D,T):
    if t<=0:return 0.,0.,0.
    if t>=T:return D,0.,0.
    u=t/T
    return D*(10*u**3-15*u**4+6*u**5),D/T*(30*u*u-60*u**3+30*u**4),D/T**2*(60*u-180*u*u+120*u**3)

def clip(x,m):return max(-m,min(m,x))
def run(ff,duration,sub):
    x=[0.,0.,0.,0.]; z=[0.,0.]; zs=0.; iqref=0.; rows=[]; peak=0.; iae=0.; isat=vsat=0; max_i=0.; dt=TS/sub
    for k in range(N):
        t=k*TS; d,q,w,pos=x; pr,wr,ar=profile(t,6.,duration)
        load=.25 if 3000<=k<5000 else 0.
        if k%10==0:
            wref=clip(KPOS*(pr-pos)+(wr if ff else 0.),WMAX)
            e=wref-w; raw=KP*e+zs+(J*ar+B*wr if ff else 0.)
            torque=clip(raw,KT*IMAX); isat+=abs(raw)>KT*IMAX
            zs+=10*TS*(KI*e+WS*(torque-raw)); iqref=torque/KT
        err=(-d,iqref-q); we=P*w
        raw=[LD*WC*err[0]+z[0]-we*LQ*q,LQ*WC*err[1]+z[1]+we*(LD*d+PSI)]
        scale=min(1.,V/max(math.hypot(*raw),1e-30)); v=[a*scale for a in raw]; vsat+=scale<1
        assert math.hypot(*v)<=V+1e-12 and abs(iqref)<=IMAX+1e-12
        z=[z[j]+TS*(R*WC*err[j]+WC*(v[j]-raw[j])) for j in range(2)]
        peak=max(peak,abs(pr-pos)); iae+=TS*abs(pr-pos); max_i=max(max_i,math.hypot(d,q))
        if k%100==0: rows.append((t,pr,pos,wr,w,iqref,q,d,load,math.hypot(*v)))
        def rhs(y):
            d,q,w,pos=y; we=P*w; te=1.5*P*(PSI+(LD-LQ)*d)*q
            return [(v[0]-R*d+we*LQ*q)/LD,(v[1]-R*q-we*(LD*d+PSI))/LQ,(te-B*w-load)/J,w]
        def add(y,a,s):return [u+s*v for u,v in zip(y,a)]
        for _ in range(sub):
            a=rhs(x);b=rhs(add(x,a,dt/2));c=rhs(add(x,b,dt/2));d=rhs(add(x,c,dt));x=[u+dt*(aa+2*bb+2*cc+dd)/6 for u,aa,bb,cc,dd in zip(x,a,b,c,d)]
    return rows,(peak,iae,x[3]-6,x[2],isat,vsat,max_i)

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    stats={}
    for name,ff,T in [('feedback',False,.6),('feedforward',True,.6),('stress',True,.12)]:
        a,_=run(ff,T,2);b,s=run(ff,T,4);stats[name]=s
        diff=max(abs(x[j]-y[j]) for x,y in zip(a,b) for j in (2,4,6,7));assert diff<1e-5
        assert abs(s[2])<.01 and abs(s[3])<.1
        with (root/f'ch21-{name}.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(('t_s','theta_ref_rad','theta_rad','omega_ref_profile_rad_s','omega_rad_s','iq_ref_A','iq_A','id_A','load_Nm','voltage_V'));w.writerows(b)
        print(name,s,'refinement',diff)
    assert stats['feedforward'][0]<stats['feedback'][0] and stats['stress'][4]>0
    # Undamped two-inertia motor-speed response: zero and pole from analytic transfer.
    jm,jl,k=.003,.005,20.
    wa=math.sqrt(k/jl);wr=math.sqrt(k*(1/jm+1/jl))
    def num(w):return k-jl*w*w
    def den(w):return k*(jm+jl)-jm*jl*w*w
    assert abs(num(wa))<1e-12 and abs(den(wr))<1e-12
    print('resonance rad/s',wa,wr,'Hz',wa/(2*math.pi),wr/(2*math.pi))
    print('PASS: tracking, limits, feedforward, refinement, two-mass frequencies')
if __name__=='__main__':main()
