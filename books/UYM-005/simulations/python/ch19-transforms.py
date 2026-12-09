"""Clarke/Park round trips, power invariance, sequence separation, dq voltage audit."""
import math
import random
import csv
from pathlib import Path
S=math.sqrt(3)

def clarke(x):
    a,b,c=x
    return (2*a-b-c)/3,(b-c)/S,(a+b+c)/3

def inverse(x):
    a,b,z=x
    return a+z,-a/2+S*b/2+z,-a/2-S*b/2+z

def park(x,t):
    a,b,z=x;c,s=math.cos(t),math.sin(t)
    return c*a+s*b,-s*a+c*b,z

def unpark(x,t):return park(x,-t)
def power_scale(x):return x[0]*math.sqrt(1.5),x[1]*math.sqrt(1.5),x[2]*S
def dot(x,y):return sum(a*b for a,b in zip(x,y))
def main():
    rng=random.Random(19); er=ep=eo=0.
    for _ in range(10000):
        v=[rng.uniform(-100,100) for _ in range(3)];i=[rng.uniform(-20,20) for _ in range(3)];t=rng.uniform(-20,20)
        vd=park(clarke(v),t);idq=park(clarke(i),t)
        er=max(er,max(abs(a-b) for a,b in zip(v,inverse(unpark(vd,t)))),max(abs(a-b) for a,b in zip(i,inverse(unpark(idq,t)))))
        ep=max(ep,abs(dot(v,i)-1.5*dot(vd[:2],idq[:2])-3*vd[2]*idq[2]))
        eo=max(eo,abs(dot(v,i)-dot(power_scale(vd),power_scale(idq))))
    assert er<1e-12 and ep<1e-10 and eo<1e-10
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    rows=[];err=0.;n=720
    for k in range(n):
        t=2*math.pi*k/n
        z=5*complex(math.cos(t),math.sin(t))+complex(math.cos(t),-math.sin(t))
        abc=inverse((z.real,z.imag,.5*math.cos(3*t)))
        d,q,z0=park(clarke(abc),t)
        err=max(err,abs(complex(d,q)-(5+complex(math.cos(2*t),-math.sin(2*t)))),abs(z0-.5*math.cos(3*t)))
        rows.append((t,*abc,d,q,z0))
    assert err<1e-12
    with (root/'ch19-sequences.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('theta_rad','ia_A','ib_A','ic_A','id_A','iq_A','i0_A'));w.writerows(rows)
    # Synthetic IPM at constant rotor speed; independently differentiate stationary flux.
    p,rs,ld,lq,pm,wm=4,.3,.0012,.002,.045,60.
    we=p*wm; ev=0.; h=1e-7
    def state(t):return -3+.7*math.sin(30*t),5+.4*math.cos(40*t),we*t+.2
    def flux(t):
        d,q,a=state(t);return unpark((ld*d+pm,lq*q,0.),a)
    for k in range(1001):
        t=k*.0002;d,q,a=state(t);dd=21*math.cos(30*t);dq=-16*math.sin(40*t)
        fa=flux(t+h);fb=flux(t-h);i=unpark((d,q,0.),a)
        v=tuple(rs*j+(u-v)/(2*h) for j,u,v in zip(i,fa,fb))
        actual=park(v,a); expected=(rs*d+ld*dd-we*lq*q,rs*q+lq*dq+we*(ld*d+pm),0.)
        ev=max(ev,max(abs(x-y) for x,y in zip(actual,expected)))
    assert ev<1e-7
    angles=[]
    for deg in range(-90,91):
        e=math.radians(deg);d,q,_=unpark((0.,5.,0.),e)
        torque=1.5*p*(pm+(ld-lq)*d)*q
        angles.append((deg,d,q,torque))
    with (root/'ch19-angle-error.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('estimated_minus_true_deg','true_id_A','true_iq_A','torque_Nm'));w.writerows(angles)
    print('roundtrip',er,'amplitude power',ep,'orthonormal power',eo)
    print('sequence error',err,'voltage error V',ev,'rows',len(rows)+len(angles))
    print('angle +30 deg',angles[120])
    print('PASS: inverse, power, sequences, rotating derivative and angle error')
if __name__=='__main__':main()
