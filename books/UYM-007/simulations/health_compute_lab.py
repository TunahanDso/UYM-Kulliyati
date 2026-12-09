"""Synthetic health-monitoring and bounded queue experiments; NumPy only."""
import numpy as np


def cusum(z, k=.5, h=8.):
    score=0.
    for i, x in enumerate(z):
        score=max(0.,score+x-k)
        if score>=h: return i
    return len(z)


def queue(arrival, service, capacity, replace):
    # Non-preemptive single worker; capacity counts waiting jobs only.
    pending=[]; finish=np.inf; active=None; completed=[]; dropped=[]
    def advance(t):
        nonlocal finish, active
        while finish<=t:
            completed.append((active,finish))
            if pending:
                active=pending.pop(0); finish+=service[active]
            else: active=None; finish=np.inf
    for i,t in enumerate(arrival):
        advance(t)
        if active is None: active=i; finish=t+service[i]
        elif len(pending)<capacity: pending.append(i)
        elif replace and capacity>0: dropped.append(pending.pop(0)); pending.append(i)
        else: dropped.append(i)
    while active is not None: advance(finish)
    ids=np.array([i for i,_ in completed]); age=np.array([t-arrival[i] for i,t in completed])
    assert len(ids)+len(dropped)==len(arrival) and len(set(ids)&set(dropped))==0
    return len(ids),len(dropped),np.quantile(age,.95),age.max(),np.mean(age<=.1)


def main():
    rng=np.random.default_rng(7035)
    # Independent standardized innovations, not closed-loop filter residuals.
    N=3000; horizon=200; fault=100
    healthy=rng.normal(size=(N,horizon)); faulty=healthy.copy(); faulty[:,fault:]+=1.5
    a=np.array([cusum(z) for z in healthy]); b=np.array([cusum(z) for z in faulty]); eligible=b>=fault
    delays=b[eligible & (b<horizon)]-fault
    false=np.mean(a<horizon); detect=len(delays)/eligible.sum()
    assert false<.1 and detect>.98 and np.median(delays)<15
    print('CUSUM healthy alarm fraction',false,'pre-fault alarms',int((~eligible).sum()),'conditional detection',detect,'delay median/p95 samples',np.median(delays),np.quantile(delays,.95))
    # Loss of absolute position fixes with known initial velocity and acceleration noise.
    P=np.diag([.04,.01]); dt=.1; F=np.array([[1,dt],[0,1]]); Q=.09*np.array([[dt**3/3,dt**2/2],[dt**2/2,dt]])
    for _ in range(100): P=F@P@F.T+Q
    expected=.04+100*.01+.09*10**3/3
    assert np.isclose(P[0,0],expected)
    print('10s blackout position sigma',np.sqrt(P[0,0]))
    # 30 Hz, service 40ms on average: overloaded. Same trace, two queue policies.
    arrival=np.arange(900)/30.; service=rng.uniform(.025,.055,len(arrival))
    fifo=queue(arrival,service,6,False); latest=queue(arrival,service,6,True)
    print('FIFO drop-new completed/dropped/p95/max/deadline',fifo)
    print('FIFO replace-old completed/dropped/p95/max/deadline',latest)
    assert latest[2]<fifo[2] and latest[4]>=fifo[4]
    print('PASS')

if __name__=='__main__':main()
