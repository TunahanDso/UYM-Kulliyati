"""Synthetic SRM coenergy, ideal-current stepper and linear voice-coil tests."""
import math
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'data'
ROOT.mkdir(parents=True,exist_ok=True)
def save(name,header,rows):
    with (ROOT/name).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)

def rk4(rhs,x,h):
    def add(x,y,s):return tuple(a+s*b for a,b in zip(x,y))
    a=rhs(x);b=rhs(add(x,a,h/2));c=rhs(add(x,b,h/2));d=rhs(add(x,c,h))
    return tuple(v+h*(p+2*q+2*r+s)/6 for v,p,q,r,s in zip(x,a,b,c,d))

def srm():
    # lambda = Lu*i + deltaL*Is*tanh(i/Is)*alignment(theta)
    lu,dl,isat,n=.002,.008,4.,6
    def co(i,t):return .5*lu*i*i+dl*isat**2*math.log(math.cosh(i/isat))*(1+math.cos(n*t))/2
    rows=[];err=0.
    for i in (1.,3.,6.,10.):
        for j in range(361):
            t=2*math.pi*j/(360*n);a=(1+math.cos(n*t))/2
            flux=lu*i+dl*isat*math.tanh(i/isat)*a
            torque=-dl*isat**2*math.log(math.cosh(i/isat))*n*math.sin(n*t)/2
            eps=1e-6;fd=(co(i,t+eps)-co(i,t-eps))/(2*eps)
            err=max(err,abs(fd-torque));assert abs(fd-torque)<1e-8
            assert abs((co(i+eps,t)-co(i-eps,t))/(2*eps)-flux)<1e-8
            rows.append((i,t,flux,torque,co(i,t)))
    save('ch17-srm.csv',('i_A','theta_rad','lambda_Wb','torque_Nm','coenergy_J'),rows)
    print('SRM rows',len(rows),'max torque FD error',err,'peak torque 10 A',max(abs(r[3]) for r in rows if r[0]==10))

def stepper(n,h):
    # Electrical command advances one full step over 80 ms; ideal phase currents.
    z,thold,j,b,load=50,.5,2e-5,.002,.1
    x=( -math.asin(load/thold)/z,0.); rows=[];peak=0.
    for k in range(round(.24/h)+1):
        t=k*h; kstep=min(n,int((k+1e-8)/round(.08/n/h)))
        # exact integer sample boundaries for selected n/h
        cmd=kstep*math.pi/(2*n)
        err=cmd-z*x[0];peak=max(peak,abs(err))
        if k%round(.001/h)==0:rows.append((t,cmd,*x,err))
        if k==round(.24/h):break
        x=rk4(lambda y:(y[1],(thold*math.sin(cmd-z*y[0])-b*y[1]-load)/j),x,h)
    assert abs(x[0]-(math.pi/2-math.asin(load/thold))/z)<1e-5
    return rows,peak

def linear(h):
    # voice coil: voltage input, opposing constant force, passive power signs
    R,L,K,m,b,F=2.,.003,8.,.4,5.,2.
    x=(0.,0.,0.,0.,0.,0.,0.);rows=[];err=0.
    def rhs(x):
        i,v,pos,*_=x
        return ((12-R*i-K*v)/L,(K*i-b*v-F)/m,v,12*i,R*i*i,b*v*v,F*v)
    for k in range(round(.6/h)+1):
        i,v,pos,ein,cu,fr,out=x
        e=ein-cu-fr-out-.5*L*i*i-.5*m*v*v;err=max(err,abs(e))
        if k%round(.001/h)==0:rows.append((k*h,i,v,pos,e))
        if k==round(.6/h):break
        x=rk4(rhs,x,h)
    veq=(K*12/R-F)/(b+K*K/R);ieq=(12-K*veq)/R
    assert abs(x[1]-veq)<1e-6 and abs(x[0]-ieq)<1e-6 and err<1e-6
    return rows,err,veq,ieq

def main():
    srm()
    for n in (1,16):
        a,pa=stepper(n,50e-6);b,pb=stepper(n,25e-6)
        diff=max(abs(x[2]-y[2]) for x,y in zip(a,b));assert diff<1e-7
        save(f'ch17-step-{n}.csv',('t_s','command_e_rad','theta_m_rad','omega_rad_s','lag_e_rad'),b)
        print('step',n,'peak lag',pb,'final',b[-1],'refinement',diff)
    a,e1,v,i=linear(50e-6);b,e2,_,_=linear(25e-6)
    diff=max(abs(x[2]-y[2]) for x,y in zip(a,b));assert diff<1e-6
    save('ch17-linear.csv',('t_s','i_A','velocity_m_s','position_m','energy_residual_J'),b)
    print('linear equilibrium',v,i,'final',b[-1],'max residual',max(e1,e2),'refinement',diff)
    print('PASS: coenergy partial derivatives, stepper equilibrium, linear energy and convergence')
if __name__=='__main__':main()
