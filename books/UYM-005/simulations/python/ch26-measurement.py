"""Synthetic ADC/Clarke skew, single-shunt dwell and fixed-priority timing tests."""
import math,csv,random
from pathlib import Path
VREF,N,G,RS=3.3,4096,20.,.005
OFF,GAIN=0.012,1.015
I=10.; F=400.; W=2*math.pi*F
LSB=VREF/N; S=math.sqrt(3)
def adc(i):
    v=VREF/2+OFF+G*RS*GAIN*i
    return max(0,min(N-1,math.floor(v/LSB)))
def decode(k,cal):
    return ((k+.5)*LSB-VREF/2-(OFF if cal else 0))/(G*RS*(GAIN if cal else 1))
def dq(a,b,t):
    beta=(a+2*b)/S;c=math.cos(t);s=math.sin(t)
    return c*a+s*beta,-s*a+c*beta

def run(skew,cal):
    e=0.;mx=0.;rows=[]
    for k in range(2000):
        t=2*math.pi*k/2000
        a=decode(adc(I*math.cos(t)),cal);b=decode(adc(I*math.cos(t+W*skew-2*math.pi/3)),cal)
        d,q=dq(a,b,t);err=math.hypot(d-I,q);e+=err*err;mx=max(mx,err)
        rows.append((t,a,b,d,q,err))
    return math.sqrt(e/len(rows)),mx,rows

def response(tasks):
    out=[]
    for j,(name,c,t,d) in enumerate(tasks):
        r=c
        for _ in range(100):
            nxt=c+sum(math.ceil(r/th)*ch for _,ch,th,_ in tasks[:j])
            if nxt==r or nxt>d: r=nxt;break
            r=nxt
        out.append((name,r,d,r<=d))
    return out

def schedule(tasks,horizon):
    pending=[];maxr={n:0 for n,_,_,_ in tasks};miss=0
    for t in range(horizon+1):
        for j,(n,c,p,d) in enumerate(tasks):
            if t<horizon and t%p==0:pending.append([j,t,c,d])
        for job in pending:
            if t==job[1]+job[3] and job[2]>0:miss+=1
        if t==horizon:break
        if pending:
            job=min(pending,key=lambda x:(x[0],x[1]));job[2]-=1
            if job[2]==0:
                n=tasks[job[0]][0];maxr[n]=max(maxr[n],t+1-job[1]);pending.remove(job)
    return maxr,miss

def main():
    root=Path(__file__).resolve().parents[1]/'data';root.mkdir(parents=True,exist_ok=True)
    results=[]
    for skew in (0,2e-6,5e-6):
        for cal in (False,True):
            rms,mx,rows=run(skew,cal);results.append((skew,cal,rms,mx));print('ADC',results[-1])
            if cal and skew==0:assert mx<.01
            with (root/f'ch26-adc-{int(skew*1e6)}-{int(cal)}.csv').open('w',newline='') as f:
                wr=csv.writer(f);wr.writerow(('theta_rad','ia_A','ib_A','id_A','iq_A','error_A'));wr.writerows(rows)
    assert results[1][2]<results[0][2] and results[5][2]>results[1][2]
    # Symmetric seven-segment SVPWM: each active vector is split into two dwells.
    # m=sqrt(3)*Vref/Vdc, sector angle in [0,pi/3].
    ts=50e-6;minwin=2e-6;windows=[]
    for m in (.1,.3,.6,.9,1.):
        valid=0
        for k in range(601):
            a=math.pi/3*k/600;t1=ts*m*math.sin(math.pi/3-a);t2=ts*m*math.sin(a)
            ok=min(t1,t2)/2>=minwin;valid+=ok
            assert t1+t2<=ts+1e-15
            windows.append((m,a,t1,t2,int(ok)))
        print('window',m,valid,'/601')
    with (root/'ch26-windows.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(('modulation','sector_rad','T1_s','T2_s','both_valid'));wr.writerows(windows)
    tasks=[('FOC',12,50,25),('speed',35,500,500),('telemetry',120,1000,1000)]
    stressed=[('FOC',27,50,25),*tasks[1:]]
    for taskset in (tasks,stressed):
        r=response(taskset);s,miss=schedule(taskset,10000);print('timing',r,s,'misses',miss)
        if taskset==tasks:assert miss==0 and all(ok for _,_,_,ok in r) and all(s[n]==v for n,v,_,_ in r)
        else:assert miss>0 and not r[0][3]
    print('PASS: ADC calibration, skew, dwell eligibility, deadline analysis')
if __name__=='__main__':main()
