"""Lossless synchronous-machine phasors and classical SMIB swing equation (pu)."""
import csv
import math
import cmath
from pathlib import Path

V,E,XD,XQ=1.,1.2,1.1,.7
H,F,PM,PMAX=3.,50.,.8,1.5
M=2*H/(2*math.pi*F)
D0=math.asin(PM/PMAX)
DU=math.pi-D0
DC=math.acos(math.cos(DU)+PM/PMAX*(DU-D0))
TC=math.sqrt(2*M*(DC-D0)/PM)

def salient(delta,e,xd,xq):
    vd,vq=V*math.sin(delta),V*math.cos(delta)
    id_,iq=(e-vq)/xd,vd/xq
    i=complex(iq,-id_)*cmath.exp(1j*delta)
    power=V*i.conjugate()
    p=V*e/xd*math.sin(delta)+V*V/2*(1/xq-1/xd)*math.sin(2*delta)
    q=V*e/xd*math.cos(delta)-V*V*(math.cos(delta)**2/xd+math.sin(delta)**2/xq)
    assert abs(power-complex(p,q))<1e-12
    return p,q,abs(i)

def energy(d,w): return .5*M*w*w-PM*d-PMAX*math.cos(d)

def run(clear,h):
    # Fault transfer is zero; exact constant acceleration before clearing.
    d=D0+PM/(2*M)*clear**2; w=PM/M*clear
    e0=energy(d,w); err=0.; peak=d; crossed=False; rows=[]
    def rhs(d,w): return w,(PM-PMAX*math.sin(d))/M
    for k in range(round(4/h)+1):
        err=max(err,abs(energy(d,w)-e0));peak=max(peak,d);crossed|=d>DU
        if k%round(.01/h)==0: rows.append((clear+k*h,d,w,energy(d,w)-e0))
        if k==round(4/h): break
        a,b=rhs(d,w); c,e=rhs(d+h*a/2,w+h*b/2)
        f,g=rhs(d+h*c/2,w+h*e/2); j,l=rhs(d+h*f,w+h*g)
        d+=h*(a+2*c+2*f+j)/6;w+=h*(b+2*e+2*g+l)/6
    assert err<1e-5
    return rows,peak,crossed,err

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    rows=[]
    for xq in (XD,XQ):
        for k in range(-180,181):
            d=math.radians(k);rows.append((xq,k,*salient(d,E,XD,xq)))
    with (root/'ch15-power-angle.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('Xq_pu','delta_deg','P_pu','Q_pu','I_pu'));w.writerows(rows)
    curves=[]
    for p in (0.,.4,.8):
        for k in range(80,201):
            e=k/100;d=math.asin(p*XD/(V*e)) if p*XD<V*e else None
            if d is None: continue
            pp,q,i=salient(d,e,XD,XD);assert abs(pp-p)<1e-12
            curves.append((p,e,math.degrees(d),q,i))
        e=math.hypot(V,p*XD/V);d=math.atan2(p*XD/V,V);pp,q,i=salient(d,e,XD,XD)
        assert abs(q)<1e-12 and abs(i-p/V)<1e-12
    with (root/'ch15-v-curves.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('P_pu','E_pu','delta_deg','Q_pu','I_pu'));w.writerows(curves)
    print('delta0, unstable, critical (deg)',*[math.degrees(x) for x in (D0,DU,DC)],'tcrit',TC)
    print('example salient 30deg',salient(math.pi/6,E,XD,XQ))
    for ratio in (.8,1.2):
        a,pa,ca,ea=run(TC*ratio,.001);b,pb,cb,eb=run(TC*ratio,.0005)
        diff=max(abs(x[1]-y[1]) for x,y in zip(a,b));assert diff<1e-5 and ca==cb==(ratio>1)
        print('ratio',ratio,'clear',TC*ratio,'peak rad',pb,'crossed',cb,'energy residual',max(ea,eb),'refinement',diff)
        with (root/f'ch15-swing-{ratio}.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(('t_s','delta_rad','delta_dot_rad_s','energy_residual_pu'));w.writerows(b)
    print('phasor rows',len(rows),'V curve rows',len(curves),'swing rows',802)
    print('PASS: dq/phasor power, unity-PF minimum, equal-area classification, energy and refinement')
if __name__=='__main__':main()
