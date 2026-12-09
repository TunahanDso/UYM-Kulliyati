"""Chapter 4 educational models, not certified safety calculations."""
import math
import random
import argparse

def propagation(k, a=.8, f=.02):
    e=0.
    for _ in range(k):
        e=a*e+f
    return e

def alarm_posterior(prior, detect, false_alarm):
    den=prior*detect+(1-prior)*false_alarm
    if den==0:
        raise ValueError("zero alarm probability")
    return prior*detect/den

def proof_average(rate, interval):
    if rate < 0 or interval <= 0:
        raise ValueError("invalid rate or interval")
    z=rate*interval
    if z<1e-4:
        return z/2-z*z/6+z**3/24-z**4/120
    return 1+math.expm1(-z)/z

def common_event(q,c):
    if not 0<=c<=q<1:
        raise ValueError("require 0<=c<=q<1")
    return c+(q-c)**2/(1-c)

def common_shock(rate,t,beta):
    if rate<0 or t<0 or not 0<=beta<=1:
        raise ValueError("invalid parameters")
    zc=beta*rate*t
    zi=(1-beta)*rate*t
    return -math.expm1(-zc)+math.exp(-zc)*math.expm1(-zi)**2

def simulate(rate,t,beta,n,seed):
    rng=random.Random(seed)
    qc=-math.expm1(-beta*rate*t)
    qi=-math.expm1(-(1-beta)*rate*t)
    return sum((rng.random()<qc) or
               ((rng.random()<qi) and (rng.random()<qi)) for _ in range(n))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--samples",type=int,default=1000000)
    parser.add_argument("--seed",type=int,default=4010)
    args=parser.parse_args()
    if args.samples<1:
        parser.error("positive samples required")
    assert propagation(3)<.05<propagation(4)
    assert math.isclose(propagation(4),.05904)
    assert math.isclose(alarm_posterior(.001,.95,.01),.00095/.01094)
    assert math.isclose(proof_average(2e-6,1000),.000999333666533,rel_tol=1e-9)
    assert math.isclose(common_event(.02,0),.0004)
    assert math.isclose(common_event(.02,.02),.02)
    assert math.isclose(common_shock(1e-5,1000,0),math.expm1(-.01)**2)
    assert math.isclose(common_shock(1e-5,1000,1),-math.expm1(-.01))
    q0=common_shock(1e-5,1000,0)
    q1=common_shock(1e-5,1000,.1)
    print(f"e4={propagation(4):.9f}, alarm_posterior={alarm_posterior(.001,.95,.01):.9f}")
    print(f"proof_1000h={proof_average(2e-6,1000):.9f}, proof_500h={proof_average(2e-6,500):.9f}")
    print(f"q0={q0:.12f}, q_beta01={q1:.12f}, ratio={q1/q0:.6f}")
    k=simulate(1e-5,1000,.1,args.samples,args.seed)
    print(f"seed={args.seed}, n={args.samples}, failures={k}, estimate={k/args.samples:.9f}")
    print("Analytic assertions passed.")

if __name__=="__main__":
    main()
