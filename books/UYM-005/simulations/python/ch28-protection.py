"""Synthetic two-node thermal and abstract fault supervisor. Not safety firmware."""
import math,csv,itertools
from pathlib import Path
TA=40.; RJ=.5; RA=2.; CJ=2.; CS=20.; PERIOD=10.
def thermal(h,cycles=200):
    x=[0.,0.,0.,0.]; peak=0.; res=0.; rows=[]
    def rhs(x,p):
        j,s,_,_=x; q=(j-s)/RJ; out=s/RA
        return [(p-q)/CJ,(q-out)/CS,p,out]
    def add(a,b,t):return [u+t*v for u,v in zip(a,b)]
    n=round(PERIOD/h)
    for k in range(n*cycles):
        p=30. if k%n<round(2/h) else 4.
        a=rhs(x,p); b=rhs(add(x,a,h/2),p); c=rhs(add(x,b,h/2),p); d=rhs(add(x,c,h),p)
        x=[u+h*(aa+2*bb+2*cc+dd)/6 for u,aa,bb,cc,dd in zip(x,a,b,c,d)]
        if k==n*(cycles-1)-1:start=x[:2]
        if k>=n*(cycles-1):
            peak=max(peak,x[0]); res=max(res,abs(x[2]-x[3]-CJ*x[0]-CS*x[1]))
            if (k+1)%round(.1/h)==0:rows.append(((k%n+1)*h,TA+x[0],TA+x[1],p))
    closure=max(abs(x[i]-start[i]) for i in (0,1))
    assert closure<1e-7 and res<1e-7
    return TA+peak,closure,res,rows

# Abstract supervisory logic: physical gate inhibition is a separate input path.
# A reset clears the latch only with healthy inputs, stopped confirmation and no enable.
def step(state,hard,valid,watchdog,hot,stopped,reset,enable):
    fault=hard or not valid or not watchdog or hot
    if fault: nxt='FAULT'
    elif state=='FAULT': nxt='READY' if reset and stopped and not enable else 'FAULT'
    elif state=='READY': nxt='RUN' if enable and not reset else 'READY'
    else: nxt='RUN' if enable and not reset else 'READY'
    gate=nxt=='RUN' and not fault and not hard
    return nxt,gate

def main():
    out=Path(__file__).resolve().parents[1]/'data';out.mkdir(parents=True,exist_ok=True)
    a=thermal(.02);b=thermal(.01);assert abs(a[0]-b[0])<1e-4
    with (out/'ch28-thermal.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('time_s','junction_C','sink_C','loss_W'));w.writerows(b[3])
    print('thermal peak, closure, residual',b[:3],'refinement',abs(a[0]-b[0]))
    count=0;rows=[]
    for state in ('READY','RUN','FAULT'):
        for args in itertools.product((False,True),repeat=7):
            hard,valid,watchdog,hot,stopped,reset,enable=args;nxt,gate=step(state,*args)
            fault=hard or not valid or not watchdog or hot
            assert not (fault and gate)
            if fault:assert nxt=='FAULT'
            if state=='FAULT':assert not gate and (nxt=='READY')==(not fault and reset and stopped and not enable)
            if gate:assert enable and not reset and state!='FAULT'
            rows.append((state,*map(int,args),nxt,int(gate)));count+=1
    with (out/'ch28-states.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('state','hard_trip','valid','watchdog','hot','stopped','reset','enable','next_state','gate'));w.writerows(rows)
    # Fault during run, persistent enable, reset with enable removed, new enable.
    s='RUN';seq=[]
    for args in [(1,1,1,0,0,0,1),(0,1,1,0,1,0,1),(0,1,1,0,1,1,1),(0,1,1,0,1,1,0),(0,1,1,0,1,0,0),(0,1,1,0,1,0,1)]:
        s,g=step(s,*args);seq.append((s,g))
    assert seq==[('FAULT',False)]*3+[('READY',False)]*2+[('RUN',True)]
    print('state combinations',count,'sequence',seq,'PASS')
if __name__=='__main__':main()
