"""Illustrative UYM-012 tolerance calculations; standard library only."""
import math
import random
import statistics

T=(.08,.05,.06)
SIG=tuple(t/3 for t in T)
L,H=.15,.45

def fit(hole,shaft):
    return hole[0]-shaft[1],hole[1]-shaft[0]

def sigma(rho=0, pair=(0,1)):
    a=(1,-1,-1)
    i,j=pair
    return math.sqrt(sum(s*s for s in SIG)+2*a[i]*a[j]*rho*SIG[i]*SIG[j])

def mc(n=200000,rho=0,uniform=False):
    rng=random.Random(1206)
    vals=[]
    for _ in range(n):
        if uniform:
            x,y,z=(rng.uniform(-t,t) for t in T)
        else:
            u,v,w=(rng.gauss(0,1) for _ in range(3))
            x=SIG[0]*u
            y=SIG[1]*(rho*u+math.sqrt(1-rho*rho)*v)
            z=SIG[2]*w
        vals.append(.30+x-y-z)
    return statistics.mean(vals),statistics.pstdev(vals),sum(L<=v<=H for v in vals)/n

def main():
    lo,hi=fit((20,20.021),(19.980,19.993))
    assert math.isclose(lo,.007) and math.isclose(hi,.041)
    assert math.isclose(.3-sum(T),.11) and math.isclose(.3+sum(T),.49)
    assert math.isclose(sigma(),.037267799624996496)
    assert math.isclose(sigma(.6),.029249881291307074)
    assert math.isclose(sigma(.6,(1,2)),.04229525846816507)
    p=math.erf(.15/(math.sqrt(2)*sigma()))
    print("normal analytic",p)
    for rho,uniform in [(0,False),(.6,False),(0,True)]:
        mean,sd,rate=mc(rho=rho,uniform=uniform)
        target=math.sqrt(sum(t*t/3 for t in T)) if uniform else sigma(rho)
        assert abs(mean-.3)<.0006 and abs(sd-target)<.0006
        print("MC",rho,uniform,mean,sd,rate)
    k=(4,1,9)
    opt=[.15*math.sqrt(x)/sum(math.sqrt(y) for y in k) for x in k]
    assert math.isclose(sum(x/t for x,t in zip(k,opt)),240)
    u=math.sqrt(.003**2+.004**2+.002**2+.001**2/12)
    assert math.isclose(u,.005392896562454478)
    print("guard band",L+2*u,H-2*u)
    print("optimal allocation",opt)
    print("thermal changes mm",20*(23e-6-12e-6)*30,-20*12e-6*30)
    print("Abbe mm",50*math.sin(.0002))
    print("All assertions passed.")

if __name__=="__main__":
    main()
