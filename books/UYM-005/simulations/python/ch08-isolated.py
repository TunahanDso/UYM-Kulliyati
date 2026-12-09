"""Ideal DAB piecewise integration, flyback DCM budget and LLC FHA. No hardware data."""
import csv
import math
import cmath
from pathlib import Path


def dab(v1, v2r, fs, l, phi):
    # phi: signed fraction of full period; bridge 2 lags for positive phi.
    t = 1/fs
    edges = sorted({0., .5, 1., phi % 1, (.5+phi) % 1})
    segments = []
    for a,b in zip(edges,edges[1:]):
        if b-a < 1e-14: continue
        mid=(a+b)/2
        s1=1 if mid < .5 else -1
        s2=1 if (mid-phi)%1 < .5 else -1
        segments.append(((b-a)*t,s1*v1,s2*v2r))
    i=0.; area=0.
    for dt,u,w in segments:
        j=i+(u-w)*dt/l
        area+=dt*(i+j)/2; i=j
    assert abs(i)<1e-10
    # Unique zero-average periodic current; ideal L alone cannot remove DC offset.
    i=-area/t; start=i; p1=p2=i2=0.; peak=abs(i)
    for dt,u,w in segments:
        j=i+(u-w)*dt/l
        p1+=u*dt*(i+j)/2; p2+=w*dt*(i+j)/2
        i2+=dt*(i*i+i*j+j*j)/3
        peak=max(peak,abs(j)); i=j
    assert abs(i-start)<1e-10
    p1/=t; p2/=t
    expected=v1*v2r/(fs*l)*phi*(1-2*abs(phi))
    assert math.isclose(p1,expected,rel_tol=1e-11,abs_tol=1e-9)
    assert math.isclose(p1,p2,rel_tol=1e-11,abs_tol=1e-9)
    return p1,math.sqrt(i2/t),peak


def llc(f, lr, cr, lm, rac):
    w=2*math.pi*f
    zp=1/(1/rac+1/(1j*w*lm))
    zs=1j*(w*lr-1/(w*cr))
    return abs(zp/(zs+zp)),cmath.phase(zs+zp)


def flyback(vg, n, lm, fs, duty, r, ae, np):
    ip=vg*duty/(lm*fs)
    p=.5*lm*ip**2*fs
    vo=math.sqrt(p*r)
    delta=n*vg*duty/vo
    assert duty+delta<1
    assert math.isclose(vo/r,.5*ip/n*delta,rel_tol=1e-12)
    return ip,p,vo,delta,vg*duty/(fs*np*ae)


def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    rows=[]
    for ratio in (.8,1.,1.2):
        for k in range(-25,26):
            phi=k/100
            rows.append((ratio,phi,*dab(48,48*ratio,100000,20e-6,phi)))
    assert len(rows)==153
    for ratio in (.8,1.,1.2):
        for phi in (.05,.1,.25):
            p,_,_=dab(48,48*ratio,100000,20e-6,phi)
            q,_,_=dab(48,48*ratio,100000,20e-6,-phi)
            assert math.isclose(p,-q,rel_tol=1e-12)
    with (root/'ch08-dab.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('V2ref_over_V1','phase_cycles','P_W','Irms_A','Ipeak_A'));w.writerows(rows)
    lr,cr,lm=20e-6,100e-9,100e-6
    fr=1/(2*math.pi*math.sqrt(lr*cr));fr2=1/(2*math.pi*math.sqrt((lr+lm)*cr))
    ll=[]
    for rac in (10.,30.,100.):
        assert math.isclose(llc(fr,lr,cr,lm,rac)[0],1,rel_tol=1e-12)
        for k in range(40,181):
            f=fr*k/100
            ll.append((rac,f,*llc(f,lr,cr,lm,rac)))
    with (root/'ch08-llc.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('Rac_ohm','f_Hz','tank_gain','input_phase_rad'));w.writerows(ll)
    fb=flyback(24,.5,60e-6,100000,.3,20,80e-6,20)
    print('flyback Ip,P,Vo,delta,dB:',fb)
    for ratio in (.8,1.,1.2):
        for phi in (0,.1,.25): print('DAB',ratio,phi,dab(48,48*ratio,100000,20e-6,phi))
    print('LLC resonances',fr,fr2,'rows',len(ll))
    print('PASS: DAB exact segment power and periodicity, odd symmetry, LLC unity at fr, flyback charge balance')
if __name__=='__main__':main()
