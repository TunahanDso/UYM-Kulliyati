"""UYM-005 chapter 04: reversible variable-inductance actuator model."""
import csv
import math
from pathlib import Path

MU0 = 4 * math.pi * 1e-7
N, A, G0 = 200, 2e-4, 0.003
K = MU0 * N**2 * A
R, M, C, KS = 4.0, 0.08, 3.0, 4000.0
END = 0.1


def inductance(x):
    assert abs(x) < 0.001, 'outside model operating envelope'
    return K / (G0 - x)


def force(i, x):
    return K * i*i / (2 * (G0-x)**2)


def energy(lam, x, u):
    return lam*lam/(2*inductance(x)) + M*u*u/2 + KS*x*x/2


def rates(t, y):
    lam, x, u = y[:3]
    i = lam / inductance(x)
    v = 3.0 if t < 0.04 else 0.0
    return (v-R*i, u, (force(i,x)-KS*x-C*u)/M,
            v*i, R*i*i, C*u*u)


def step(t, y, h):
    # Use a constant input on each integration interval, including endpoints.
    # The event at 0.04 s is aligned with both tested grids.
    v = 3.0 if t < 0.04-1e-12 else 0.0
    def f(z):
        lam,x,u=z[:3]; i=lam/inductance(x)
        return (v-R*i,u,(force(i,x)-KS*x-C*u)/M,v*i,R*i*i,C*u*u)
    def add(a,b,k): return tuple(x+k*z for x,z in zip(a,b))
    k1=f(y); k2=f(add(y,k1,h/2)); k3=f(add(y,k2,h/2)); k4=f(add(y,k3,h))
    return tuple(a+h*(b+2*c+2*d+e)/6 for a,b,c,d,e in zip(y,k1,k2,k3,k4))


def run(h):
    y=(0.0,)*6; rows=[]
    for j in range(round(END/h)+1):
        t=j*h; lam,x,u,ein,ecu,ed=y
        i=lam/inductance(x); e=energy(lam,x,u)
        rows.append((t,lam,x,u,i,force(i,x),ein,ecu,ed,e,ein-ecu-ed-e))
        if j<round(END/h): y=step(t,y,h)
    return rows


def main():
    # Force from fixed-current coenergy, fixed-flux energy, and gap pressure.
    for x in (0.0,0.0003,0.0006):
        for i in (-0.75,0.0,0.75):
            d=1e-7; lam=inductance(x)*i
            fc=(inductance(x+d)-inductance(x-d))*i*i/(4*d)
            fe=-(lam*lam/(2*inductance(x+d))-lam*lam/(2*inductance(x-d)))/(2*d)
            b=MU0*N*i/(G0-x); fm=A*b*b/(2*MU0)
            for val in (fc,fe,fm): assert math.isclose(val,force(i,x),rel_tol=1e-8,abs_tol=1e-10)
    coarse=run(2e-5); fine=run(1e-5)
    e1=max(abs(r[-1]) for r in coarse); e2=max(abs(r[-1]) for r in fine)
    assert e2<e1<1e-7
    assert abs(max(r[2] for r in coarse)-max(r[2] for r in fine))<1e-7
    assert max(abs(r[2]) for r in fine)<0.001
    root=Path(__file__).resolve().parents[1]/'data'; root.mkdir(parents=True,exist_ok=True)
    with (root/'ch04-actuator.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(('t_s','lambda_Wb_turn','x_m','velocity_m_s','current_A','force_N','input_J','copper_J','damping_J','stored_J','residual_J'));w.writerows(coarse)
    print('samples',len(coarse),len(fine),'residuals',e1,e2)
    print('peak_x',max(r[2] for r in coarse),'peak_i',max(r[4] for r in coarse),'peak_f',max(r[5] for r in coarse))
    print('end',coarse[-1]);print('PASS: virtual work, field stress, energy, refinement, operating envelope, CSV')

if __name__=='__main__': main()
