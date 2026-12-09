"""Lumped cable and differential-mode filter, synthetic examples only."""
import math, cmath, csv
from pathlib import Path

def response(f,L,C,R,load):
    s=2j*math.pi*f
    z=1/(1/load+s*C)
    return z/(R+s*L+z)

def transient(h,R):
    L,C,V=200e-9,2e-9,48.
    i,v,ein,loss=0.,0.,0.,0.; peak=0.;res=0.;rows=[]
    def rhs(x):
        i,v,_,_=x
        return ((V-R*i-v)/L,i/C,V*i,R*i*i)
    def add(x,k,s):return [a+s*b for a,b in zip(x,k)]
    x=[i,v,ein,loss]
    for k in range(round(2e-6/h)+1):
        i,v,ein,loss=x;peak=max(peak,v);res=max(res,abs(ein-loss-.5*L*i*i-.5*C*v*v))
        if k%round(10e-9/h)==0:rows.append((k*h,i,v,ein,loss))
        if k==round(2e-6/h):break
        a=rhs(x);b=rhs(add(x,a,h/2));c=rhs(add(x,b,h/2));d=rhs(add(x,c,h));x=[u+h*(aa+2*bb+2*cc+dd)/6 for u,aa,bb,cc,dd in zip(x,a,b,c,d)]
    assert res<1e-8
    return peak,res,rows

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    for R in (1.,10.,20.):
        a,_,_=transient(.2e-9,R);b,res,rows=transient(.1e-9,R)
        z=R/20; exact=48*(1+math.exp(-math.pi*z/math.sqrt(1-z*z))) if z<1 else 48
        assert abs(b-exact)<.001 and abs(a-b)<.001
        with (root/f'ch27-step-{int(R)}.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(('t_s','i_A','v_V','input_J','loss_J'));w.writerows(rows)
        print('step',R,'peak',b,'exact',exact,'residual',res,'refinement',abs(a-b))
    L,C,load=10e-6,10e-6,10.
    rows=[]
    for R in (.05,1.):
        for k in range(401):
            f=10**(2+k/100); H=response(f,L,C,R,load);rows.append((R,f,20*math.log10(abs(H)),math.degrees(cmath.phase(H))))
        assert abs(response(0,L,C,R,load)-load/(R+load))<1e-12
        print('filter',R,'peak dB',max(x[2] for x in rows if x[0]==R),'100kHz dB',20*math.log10(abs(response(1e5,L,C,R,load))))
    with (root/'ch27-filter.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('series_R_ohm','freq_Hz','gain_dB','phase_deg'));w.writerows(rows)
    assert max(x[2] for x in rows if x[0]==1.)<max(x[2] for x in rows if x[0]==.05)
    print('PASS: step peak, energy, refinement, DC gain and damping; CSV rows',603+len(rows))
if __name__=='__main__':main()
