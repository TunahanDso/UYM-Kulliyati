"""UYM-009 ch06: deterministic and stochastic timing laboratory."""
import math
import random
import csv
import sys

def fifo(arrivals, services):
    end=0.0
    for a,s in zip(arrivals,services):
        start=max(a,end)
        end=start+s
        yield start-a,end-a

def bounds(b,r,R,T):
    if r>R or R<=0: raise ValueError("no finite bound")
    return b+r*T,T+b/R

def mm1(lam,mu,n=200000,warmup=10000):
    rng=random.Random(9006)
    a=end=0.0
    samples=[]
    for k in range(n+warmup):
        a+=rng.expovariate(lam)
        end=max(a,end)+rng.expovariate(mu)
        if k>=warmup: samples.append(end-a)
    return samples

def loss_experiment(n,a,b,correlated):
    rng=random.Random(9007 if correlated else 9008)
    p=a/(a+b)
    bad=rng.random()<p
    lost=triples=0
    streak=0
    for _ in range(n):
        fail=bad if correlated else rng.random()<p
        lost+=fail
        streak=streak+1 if fail else 0
        triples+=streak>=3
        if correlated:
            if bad: bad=not(rng.random()<b)
            else: bad=rng.random()<a
    return lost/n,triples/(n-2)

def age_experiment(n,p,T,d):
    rng=random.Random(9009)
    # Initialize at a successful reception, integrate complete intervals.
    last=0
    area=duration=0.0
    for k in range(1,n+1):
        if rng.random()>=p:
            y=(k-last)*T
            area+=d*y+y*y/2
            duration+=y
            last=k
    return area/duration

def main():
    waits=list(fifo([0,100,200,300],[60,150,60,60]))
    assert [w for w,_ in waits]==[0,0,50,10]
    q,d=bounds(4000,6.4e6,50e6,40e-6)
    assert math.isclose(q,4256)
    assert math.isclose(d,120e-6)
    assert math.isclose(sum([80e-6,d,100e-6,d,120e-6]),540e-6)
    try: bounds(1,2,1,0)
    except ValueError: pass
    else: raise AssertionError("unstable envelope accepted")
    x=mm1(8000,10000)
    mean=sum(x)/len(x)
    p99=sorted(x)[math.ceil(.99*len(x))-1]
    miss=sum(t>.001 for t in x)/len(x)
    assert abs(mean/.0005-1)<.08
    assert abs(p99/(-math.log(.01)/2000)-1)<.12
    assert abs(miss-math.exp(-2))<.02
    independent=loss_experiment(500000,.01,.09,False)
    burst=loss_experiment(500000,.01,.09,True)
    assert abs(independent[0]-.1)<.005
    assert abs(burst[0]-.1)<.015
    assert abs(independent[1]-.001)<.0003
    assert abs(burst[1]-.08281)<.015
    age=age_experiment(500000,.1,.001,.0002)
    expected=.0002+.001*1.1/(2*.9)
    assert abs(age/expected-1)<.015
    assert math.isclose(age_experiment(1000,0,.001,.0002),.0007)
    writer=csv.writer(sys.stdout)
    writer.writerow(["metric","value","unit"])
    writer.writerows([("mm1_mean",mean,"s"),("mm1_p99",p99,"s"),("mm1_deadline_miss",miss,"probability"),("iid_loss",independent[0],"probability"),("iid_triple",independent[1],"probability"),("burst_loss",burst[0],"probability"),("burst_triple",burst[1],"probability"),("mean_aoi",age,"s"),("netcal_backlog",q,"bit"),("netcal_delay",d,"s")])
if __name__=="__main__":
    main()
