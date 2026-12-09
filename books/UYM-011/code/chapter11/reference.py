"""Independent RK4 reference for the educational Modelica servo.
Not a Modelica compiler; no experimental measurements."""
import csv
import math
from pathlib import Path
L,R0,J,B,K,V,C,RTH,TA=.02,2.,.02,.04,.08,4.,20.,4.,298.15

def rhs(x,alpha):
    i,w,theta,T,ein,eout=x
    r=R0*(1+alpha*(T-TA))
    if r<=0: raise ValueError("invalid resistance")
    heat=r*i*i+B*w*w
    q=(T-TA)/RTH
    return ((V-r*i-K*w)/L,(K*i-B*w)/J,w,(heat-q)/C,V*i,q)

def rk4(x,h,alpha):
    def add(a,b,s): return tuple(v+s*d for v,d in zip(a,b))
    a=rhs(x,alpha); b=rhs(add(x,a,h/2),alpha)
    c=rhs(add(x,b,h/2),alpha); d=rhs(add(x,c,h),alpha)
    return tuple(v+h*(i+2*j+2*k+l)/6 for v,i,j,k,l in zip(x,a,b,c,d))

def run(h,alpha,Tend=20.):
    n=round(Tend/h)
    if not math.isclose(n*h,Tend): raise ValueError("nonintegral grid")
    x=(0.,0.,0.,TA,0.,0.); rows=[]
    for k in range(n+1):
        i,w,theta,T,ein,eout=x
        H=.5*L*i*i+.5*J*w*w
        U=C*(T-TA)
        residual=H+U-ein+eout
        rows.append((k*h,i,w,theta,T,R0*(1+alpha*(T-TA)),H,U,ein,eout,residual))
        if k<n: x=rk4(x,h,alpha)
    return rows,max(abs(row[-1]) for row in rows)

def main():
    root=Path(__file__).parent
    for name,alpha in (("coupled",.0039),("constant",0.)):
        coarse,ec=run(.002,alpha); fine,ef=run(.001,alpha)
        assert ef<1e-5
        assert max(abs(a-b) for a,b in zip(coarse[-1][1:5],fine[-1][1:5]))<1e-5
        with (root/(name+"_reference.csv")).open("w",newline="",encoding="utf8") as f:
            writer=csv.writer(f)
            writer.writerow(("time_s","i_A","w_rad_s","theta_rad","T_K","R_Ohm","H_J","U_J","Ein_J","Eout_J","residual_J"))
            writer.writerows(fine[::10])
        print(name,"final",fine[-1],"max residual",ec,ef)
if __name__=="__main__":
    main()
