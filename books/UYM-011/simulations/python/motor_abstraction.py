"""Chapter 3: full and reduced synthetic motor models, RK4."""
import math
import csv
from pathlib import Path

L,R,kt,ke,J,b,v=.02,2,.08,.08,.02,.04,4.
def full(x):
    i,w=x
    return ((v-R*i-ke*w)/L,(kt*i-b*w)/J)
def reduced(x):
    w=x[0]
    return ((kt*v/R-(b+kt*ke/R)*w)/J,)
def rk4(f,x,h):
    add=lambda a,k,s:tuple(i+s*j for i,j in zip(a,k))
    k1=f(x); k2=f(add(x,k1,h/2))
    k3=f(add(x,k2,h/2)); k4=f(add(x,k3,h))
    return tuple(a+h*(i+2*j+2*k+l)/6 for a,i,j,k,l in zip(x,k1,k2,k3,k4))
def run(h=.0005,T=2.):
    a=(0.,0.); r=(0.,); rows=[]
    for k in range(round(T/h)+1):
        rows.append((k*h,a[0],a[1],r[0],a[1]-r[0]))
        a=rk4(full,a,h); r=rk4(reduced,r,h)
    errors=[row[-1] for row in rows]
    return rows,max(map(abs,errors)),math.sqrt(sum(e*e for e in errors)/len(errors))
if __name__=="__main__":
    rows,e,r=run()
    _,fine,_=run(.00025)
    assert abs(e-fine)<1e-5
    assert e<.1
    print(f"sampled max={e:.8f}, sampled RMS={r:.8f}")
    with Path(__file__).with_name("motor_abstraction.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(("t_s","i_A","full_rad_s","reduced_rad_s","error_rad_s")); w.writerows(rows)
