"""Ideal constant-flux brushed DC machine, four signed operating points and energy audit."""
import csv
import math
from pathlib import Path

R,L,K,J,B=.8,.002,.12,.005,.002

def equilibrium(v,load):
    w=(K*v-R*load)/(K*K+R*B)
    return (v-K*w)/R,w

def rhs(x,v,load):
    i,w=x[:2]
    return ((v-R*i-K*w)/L,(K*i-B*w-load)/J,v*i,load*w,R*i*i,B*w*w)

def step(x,v,load,h):
    def add(a,b,s): return tuple(u+s*z for u,z in zip(a,b))
    a=rhs(x,v,load); b=rhs(add(x,a,h/2),v,load)
    c=rhs(add(x,b,h/2),v,load); d=rhs(add(x,c,h),v,load)
    return tuple(u+h*(k+2*m+2*n+p)/6 for u,k,m,n,p in zip(x,a,b,c,d))

def stored(x): return .5*L*x[0]**2+.5*J*x[1]**2

def run(wref,iref,h):
    v=R*iref+K*wref; load=K*iref-B*wref
    x=(0.,.8*wref,0.,0.,0.,0.); e0=stored(x)
    rows=[]; err=0.; n=round(3/h); stride=round(.001/h)
    for k in range(n+1):
        i,w,ein,esh,ecu,efr=x
        residual=ein-esh-ecu-efr-(stored(x)-e0)
        err=max(err,abs(residual))
        if k%stride==0: rows.append((k*h,i,w,v,load,v*i,load*w,ecu,efr,residual))
        if k<n: x=step(x,v,load,h)
    assert abs(x[0]-iref)<.001 and abs(x[1]-wref)<.01
    assert err<1e-6
    return rows,err

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    allrows=[]; maxerr=0.; maxdiff=0.
    for q,w,i in ((1,100.,4.),(2,100.,-4.),(3,-100.,-4.),(4,-100.,4.)):
        v=R*i+K*w; load=K*i-B*w
        ie,we=equilibrium(v,load)
        assert math.isclose(ie,i,abs_tol=1e-12) and math.isclose(we,w,abs_tol=1e-12)
        assert math.isclose(v*i,load*w+R*i*i+B*w*w,abs_tol=1e-12)
        a,e1=run(w,i,1e-4); b,e2=run(w,i,5e-5)
        diff=max(abs(x[2]-y[2]) for x,y in zip(a,b)); assert diff<1e-5
        maxerr=max(maxerr,e1,e2); maxdiff=max(maxdiff,diff)
        allrows.extend((q,*row) for row in b)
        print('quadrant',q,'V',v,'load',load,'Pe',v*i,'Pshaft',load*w,'end',b[-1][1:3],'residual',e2)
    with (root/'ch12-four-quadrants.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.writer(f);wr.writerow(('quadrant','t_s','i_A','omega_rad_s','v_V','load_Nm','Pe_W','Pshaft_W','Ecu_J','Efr_J','energy_residual_J'));wr.writerows(allrows)
    print('max residual',maxerr,'max speed refinement',maxdiff,'rows',len(allrows))
    print('PASS: equilibrium, signed power, energy conservation, refinement')
if __name__=='__main__':main()
