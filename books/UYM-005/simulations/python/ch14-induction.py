"""Balanced steady-state induction-machine equivalent circuit, RMS phasors."""
import csv
import math
from pathlib import Path

R1,R2,X1,X2,XM,RC,P=0.5,0.35,0.8,0.65,18.,150.,2

def circuit(s,f=50.,v=48.):
    scale=f/50
    z1=complex(R1,X1*scale)
    zm=1/(1/RC+1/complex(0,XM*scale))
    y2=0j if s==0 else s/complex(R2,s*X2*scale)
    zp=1/(1/zm+y2)
    i1=v/(z1+zp); e=v-z1*i1; i2=e*y2
    vth=v*zm/(z1+zm); zth=z1*zm/(z1+zm)
    i2th=vth*y2/(1+zth*y2)
    assert abs(i2-i2th)<1e-10
    ws=2*math.pi*f/P; w=(1-s)*ws
    pin=3*(v*i1.conjugate()).real
    pcu1=3*R1*abs(i1)**2; pcore=3*abs(e)**2/RC
    pcu2=3*R2*abs(i2)**2
    pag=0. if s==0 else pcu2/s
    pconv=pag-pcu2; torque=pag/ws
    residual=pin-pcu1-pcore-pcu2-pconv
    assert abs(residual)<1e-8
    assert abs(torque*w-pconv)<1e-8
    pf=pin/(3*v*abs(i1))
    return w,abs(i1),abs(i2),pf,pin,pcu1,pcore,pcu2,pag,pconv,torque,residual

def breakdown(f,v):
    scale=f/50; z1=complex(R1,X1*scale); zm=1/(1/RC+1/complex(0,XM*scale))
    zth=z1*zm/(z1+zm)
    return R2/math.hypot(zth.real,zth.imag+X2*scale)

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    rows=[]
    for f in (10.,25.,50.,75.):
        v=48*min(f/50,1.)
        for k in range(-500,1501):
            s=k/1000
            rows.append((f,v,s,*circuit(s,f,v)))
        sb=breakdown(f,v)
        if sb<1:
            for sign in (-1,1):
                sp=sign*sb; t=abs(circuit(sp,f,v)[-2])
                assert t>=max(abs(circuit(sp-.001,f,v)[-2]),abs(circuit(sp+.001,f,v)[-2]))
        print('f,V,smax,Tmax',f,v,sb,circuit(sb,f,v)[-2])
    for s in (-.05,0,.05,1.,1.2):
        print('s',s,'values',circuit(s))
    with (root/'ch14-induction-map.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('f_Hz','Vphase_rms','slip','omega_rad_s','I1_A','I2ref_A','signed_PF','Pin_W','Pcu1_W','Pcore_W','Pcu2_W','Pag_W','Pconv_W','Te_Nm','residual_W'));w.writerows(rows)
    print('rows',len(rows),'max residual',max(abs(row[-1]) for row in rows))
    print('PASS: Thevenin equivalence, signed power, torque power, breakdown extrema')
if __name__=='__main__':main()
