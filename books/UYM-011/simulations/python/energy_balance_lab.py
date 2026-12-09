"""Energy consistency of a synthetic DC motor; standard library."""
import csv
import math
from pathlib import Path

L,R,J,B,K,V,LOAD=.02,2.,.02,.04,.08,4.,0.
def rhs(x):
    i,w,ein,eload,er,eb=x
    return ((V-R*i-K*w)/L,(K*i-B*w-LOAD)/J,
            V*i,LOAD*w,R*i*i,B*w*w)
def rk4(x,h):
    def add(a,b,s): return tuple(v+s*d for v,d in zip(a,b))
    k1=rhs(x); k2=rhs(add(x,k1,h/2))
    k3=rhs(add(x,k2,h/2)); k4=rhs(add(x,k3,h))
    return tuple(v+h*(a+2*b+2*c+d)/6
                 for v,a,b,c,d in zip(x,k1,k2,k3,k4))
def run(h,T=2.):
    n=round(T/h)
    assert math.isclose(n*h,T)
    x=(0.,)*6
    rows=[]
    for k in range(n+1):
        i,w,ein,eload,er,eb=x
        H=.5*L*i*i+.5*J*w*w
        residual=H-ein+eload+er+eb
        wrong=H-ein+eload+eb
        rows.append((k*h,i,w,H,ein,eload,er,eb,residual,wrong))
        if k<n: x=rk4(x,h)
    return rows,max(abs(r[-2]) for r in rows)
def main():
    coarse,ec=run(.002)
    fine,ef=run(.001)
    finer,eff=run(.0005)
    assert eff<ef<ec
    assert eff<1e-6
    assert abs(finer[-1][-1])>1
    assert abs(finer[-1][2]-fine[-1][2])<1e-6
    with Path(__file__).with_name("energy_balance.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(("t_s","i_A","omega_rad_s","H_J","input_J","load_J","copper_J","friction_J","residual_J","missing_copper_residual_J"))
        w.writerows(finer)
    print("max residual J:",ec,ef,eff)
    print("final:",finer[-1])
if __name__=="__main__":
    main()
