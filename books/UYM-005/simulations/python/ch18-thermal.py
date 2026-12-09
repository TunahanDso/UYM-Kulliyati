"""Synthetic motor loss map and two-node thermal energy balance."""
import csv
import math
from pathlib import Path
R0,ALPHA,TA,KT=.25,.00393,25.,.3
CW,CH,RWH,RHA=120.,600.,.6,.9

def losses(torque,w,tw):
    i=torque/KT
    cu=1.5*R0*(1+ALPHA*(tw-TA))*i*i
    fe=.025*abs(w)+.0003*w*w
    mech=.015*abs(w)+.0002*w*w
    return cu,fe,mech

def steady(torque,w):
    cu0,fe,mech=losses(torque,w,TA)
    gain=ALPHA*cu0*(RWH+RHA)
    if gain>=1: raise ValueError('no stable equilibrium in linear model')
    tw=TA+((RWH+RHA)*cu0+RHA*(fe+mech))/(1-gain)
    cu,fe,mech=losses(torque,w,tw)
    th=TA+RHA*(cu+fe+mech)
    assert abs((tw-th)/RWH-cu)<1e-9
    return tw,th,cu,fe,mech

def run(mode,h):
    x=(TA,TA,0.,0.); rows=[]; err=0.; peak=TA
    for k in range(round(1800/h)+1):
        t=k*h
        torque=(3. if k%round(60/h)<round(15/h) else 0.) if mode=='pulse' else 1.5
        w=100.
        tw,th,ein,eout=x; peak=max(peak,tw)
        residual=ein-eout-CW*(tw-TA)-CH*(th-TA);err=max(err,abs(residual))
        if k%round(1/h)==0: rows.append((t,torque,tw,th,residual))
        if k==round(1800/h):break
        def rhs(z):
            a,b=z[:2];cu,fe,mech=losses(torque,w,a);q=(a-b)/RWH;out=(b-TA)/RHA
            return ((cu-q)/CW,(q+fe+mech-out)/CH,cu+fe+mech,out)
        def add(a,b,s):return tuple(v+s*y for v,y in zip(a,b))
        a=rhs(x);b=rhs(add(x,a,h/2));c=rhs(add(x,b,h/2));d=rhs(add(x,c,h))
        x=tuple(v+h*(a1+2*b1+2*c1+d1)/6 for v,a1,b1,c1,d1 in zip(x,a,b,c,d))
    assert err<1e-5
    return rows,peak,err

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    def save(name,header,rows):
        with (root/name).open('w',newline='') as f:
            wr=csv.writer(f);wr.writerow(header);wr.writerows(rows)
    grid=[]
    for ti in range(1,31):
        t=ti/10
        for w in range(10,301,10):
            tw,th,cu,fe,mech=steady(t,w);out=t*w;eta=out/(out+cu+fe+mech)
            assert 0<eta<1
            grid.append((t,w,tw,th,cu,fe,mech,eta))
    save('ch18-map.csv',('shaft_torque_Nm','speed_rad_s','winding_C','housing_C','copper_W','iron_W','mechanical_W','efficiency'),grid)
    print('steady at 1.5 Nm,100 rad/s',steady(1.5,100))
    print('grid rows',len(grid),'max eta',max(grid,key=lambda r:r[-1]))
    for mode in ('constant','pulse'):
        a,pa,ea=run(mode,.5);b,pb,eb=run(mode,.25)
        diff=max(abs(x[2]-y[2]) for x,y in zip(a,b));assert diff<1e-6
        save(f'ch18-{mode}.csv',('time_s','torque_Nm','winding_C','housing_C','energy_residual_J'),b)
        print(mode,'peak',pb,'end',b[-1],'residual',max(ea,eb),'refinement',diff)
    try:steady(10,100)
    except ValueError:pass
    else:raise AssertionError('unstable model not detected')
    print('PASS: thermal fixed point, map bounds, energy, convergence, instability guard')
if __name__=='__main__':main()
