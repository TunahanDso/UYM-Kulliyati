"""Ideal diode DC-DC converters: switched CCM/DCM and analytical checks."""
import csv
import math
from pathlib import Path

VIN, FS, L, C, D = 24., 50000., 100e-6, 220e-6, .4
T = 1/FS


def gain(kind, r):
    k = 2*L*FS/r
    if kind == 'buck':
        m = D if k >= 1-D else 2/(1+math.sqrt(1+4*k/D**2))
        kb = 1-D
    elif kind == 'boost':
        m = 1/(1-D) if k >= D*(1-D)**2 else (1+math.sqrt(1+4*D**2/k))/2
        kb = D*(1-D)**2
    else:
        m = D/(1-D) if k >= (1-D)**2 else D/math.sqrt(k)
        kb = (1-D)**2
    return m, 'CCM' if k >= kb else 'DCM'


def rates(kind, on, i, v, r):
    # v is positive magnitude, physical buck-boost output is negative.
    if on:
        vl = VIN-v if kind == 'buck' else VIN
        ic = i-v/r if kind == 'buck' else -v/r
        pin = VIN*i
    elif i <= 0 and (kind != 'boost' or VIN <= v):
        return 0., -v/(r*C), 0.
    else:
        vl = VIN-v if kind == 'boost' else -v
        ic = i-v/r
        pin = VIN*i if kind == 'boost' else 0.
    return vl/L, ic/C, pin


def simulate(kind, r, n=200, cycles=5000):
    # Midpoint integration with diode event split on reaching zero current.
    # Start near analytic operating point, settle for the specified cycles.
    m, mode = gain(kind,r)
    v=VIN*m
    i=0. if mode=='DCM' else (v/r if kind=='buck' else v/(r*(1-D)))-VIN*D*T/(2*L)*(1-D if kind=='buck' else 1)
    h=T/n; on_steps=round(D*n); assert abs(on_steps-D*n)<1e-9
    sumv=sumi=sumout=sumin=0.; imin=math.inf; imax=-math.inf; vmin=math.inf; vmax=-math.inf
    count=0; zero=0
    for cyc in range(cycles):
        for j in range(n):
            on=j<on_steps
            di,dv,pi=rates(kind,on,i,v,r)
            im=i+.5*h*di; vm=v+.5*h*dv
            d2i,d2v,p2=rates(kind,on,im,vm,r)
            ni=i+h*d2i; nv=v+h*d2v
            if not on and i>0 and (im<=0 or ni<0):
                # Estimate zero event using slope at start; integrate remaining interval at i=0.
                tau=min(h,max(0.,-i/di)) if di<0 else h
                _,dv_mid,p2=rates(kind,False,max(i/2,1e-30),v+.5*tau*dv,r)
                ve=v+tau*dv_mid
                rest=h-tau; nv=ve*math.exp(-rest/(r*C)); ni=0.
                p2*=tau/h
            elif ni<0:
                # Ideal diode blocks reverse current; input is positive in all cases studied.
                ni=0.
            if cyc>=cycles-20:
                sumv+=.5*(v+nv); sumi+=.5*(i+ni); sumout+=vm*vm/r; sumin+=p2; count+=1
                imin=min(imin,i,ni); imax=max(imax,i,ni);vmin=min(vmin,v,nv);vmax=max(vmax,v,nv)
                zero+=int(i==0 and ni==0)
            i,v=ni,nv
    return kind,r,n,mode,m,sumv/count/VIN,imin,imax,vmax-vmin,zero/count,sumin/count,sumout/count


def main():
    rows=[]
    for kind in ('buck','boost','buckboost'):
        for r in (10.,200.):
            for n in (100,200):
                row=simulate(kind,r,n,1500);rows.append(row)
                print(row)
                assert abs(row[5]-row[4])/row[4]<.015
                assert (row[6]>0 if row[3]=='CCM' else row[9]>.01)
                assert abs(row[10]-row[11])/row[11]<.025
            assert abs(rows[-1][5]-rows[-2][5])/rows[-1][5]<.005
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    with (root/'ch07-converter-validation.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('topology','R_ohm','steps_per_period','mode','gain_analytical','gain_simulated','Imin_A','Imax_A','Vpp_V','zero_fraction','Pin_W','Pout_W'));w.writerows(rows)
    print('PASS: gains, conduction modes, power balance, step refinement, CSV')
if __name__=='__main__':main()
