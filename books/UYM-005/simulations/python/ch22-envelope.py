"""Steady IPMSM current/voltage constrained envelope; no hardware limits implied."""
import math,csv,random
from pathlib import Path
P,LD,LQ,PSI,I,V=4,.0012,.002,.045,45.,48/math.sqrt(3)
A=LQ-LD

def torque(d,q):return 1.5*P*(PSI-A*d)*q
def voltage(d,q,w,r):return math.hypot(r*d-w*LQ*q,r*q+w*(LD*d+PSI))

def qbound(d,w,r):
    c=(r*d)**2+(w*(LD*d+PSI))**2-V*V
    if c>0:return None
    a=r*r+(w*LQ)**2;b=2*r*w*(PSI-A*d)
    qv=math.inf if a==0 else (-2*c)/(b+math.sqrt(b*b-4*a*c)) if c<0 else 0.
    return min(math.sqrt(max(0,I*I-d*d)),qv)

def solve(w,r,n):
    best=None
    for k in range(n+1):
        d=-I+2*I*k/n;q=qbound(d,w,r)
        if q is None:continue
        t=torque(d,q)
        if best is None or t>best[0]:best=(t,d,q)
    if best is None:return None
    t,d,q=best;u=voltage(d,q,w,r);i=math.hypot(d,q)
    assert u<=V+1e-9 and i<=I+1e-9
    return t,d,q,i,u

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    d0=-2*A*I*I/(PSI+math.sqrt(PSI**2+8*A*A*I*I));q0=math.sqrt(I*I-d0*d0)
    base=V/math.hypot(LD*d0+PSI,LQ*q0)/P
    print('MTPA',d0,q0,torque(d0,q0),'ideal base mechanical',base)
    rng=random.Random(22);err=0.;rows=[];counts={}
    for r in (0.,.3):
        for wm in range(0,1601,20):
            w=P*wm;a=solve(w,r,9000);b=solve(w,r,18000);assert a and b
            t,d,q,i,u=b;err=max(err,abs(t-a[0]));assert t>=a[0]-1e-12
            regime=('I' if I-i<.02 else '')+('V' if V-u<.02 else '')
            counts[(r,regime)]=counts.get((r,regime),0)+1
            rows.append((r,wm,d,q,t,wm*t,i,u,1.5*r*i*i,regime))
            if wm in (0,100,200,400,800,1600):
                for _ in range(5000):
                    rad=I*math.sqrt(rng.random());ang=math.pi*rng.random();dd=rad*math.cos(ang);qq=rad*math.sin(ang)
                    if voltage(dd,qq,w,r)<=V:assert torque(dd,qq)<=t+1e-3
                print(r,wm,regime,tuple(round(v,8) for v in (t,d,q,i,u,wm*t)))
            if r==0 and wm<=base:assert abs(t-torque(d0,q0))<1e-5
            if r==0 and wm>base:
                f=V/w;x=-2*A*f*f/(PSI*LQ+math.sqrt((PSI*LQ)**2+8*A*A*f*f));dm=(x-PSI)/LD;qm=math.sqrt(f*f-x*x)/LQ
                if math.hypot(dm,qm)<=I:assert abs(t-torque(dm,qm))<1e-4
    assert err<.003
    with (root/'ch22-envelope.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(('R_ohm','omega_m_rad_s','id_A','iq_A','torque_Nm','conversion_W','current_A','voltage_V','copper_W','active_limits'));wr.writerows(rows)
    print('rows',len(rows),'counts',counts,'max torque refinement',err)
    print('PASS: current/voltage feasibility, nested grid, polar challenge, analytic MTPA/MTPV')
if __name__=='__main__':main()
