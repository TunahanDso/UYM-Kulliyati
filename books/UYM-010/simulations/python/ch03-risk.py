"""Educational risk models; no real-world safety claim. Python standard library."""
import math
import random
import argparse

def at_least_one(p,n):
    if not 0 <= p <= 1 or n < 0:
        raise ValueError("invalid probability or count")
    if n == 0:
        return 0.
    if p == 1:
        return 1.
    return -math.expm1(n*math.log1p(-p))

def beta1_cdf(p,b):
    return at_least_one(p,b)

def beta1_quantile(q,b):
    return -math.expm1(math.log1p(-q)/b)

def wilson(k,n,z=1.959963984540054):
    p=k/n
    den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0.,center-half),min(1.,center+half)

def gap(v,tau,a):
    return .7-.1-v*tau-v*v/(2*a)

def simulate(n,seed):
    rng=random.Random(seed)
    k=0
    total=0.
    total2=0.
    for _ in range(n):
        g=gap(rng.uniform(.9,1.3),rng.uniform(.04,.12),rng.uniform(1.6,2.4))
        k+=g<0
        total+=g
        total2+=g*g
    mean=total/n
    return k,mean,total2/n-mean*mean

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--samples",type=int,default=100000)
    parser.add_argument("--seed",type=int,default=3010)
    args=parser.parse_args()
    if args.samples <= 0:
        parser.error("samples must be positive")
    assert abs(at_least_one(.00006,1000)-.05823716)<1e-6
    assert math.isclose(beta1_cdf(beta1_quantile(.95,1001),1001),.95)
    assert math.ceil(math.log(.05)/math.log1p(-.0001))==29956
    assert 4>3 and .0011*10.1 < .001*1000
    assert gap(.9,.04,2.4)>0 and gap(1.3,.12,1.6)<0
    k,mean,var=simulate(args.samples,args.seed)
    lo,hi=wilson(k,args.samples)
    print(f"seed={args.seed}, samples={args.samples}, violations={k}")
    print(f"p_hat={k/args.samples:.9f}, Wilson95=[{lo:.9f}, {hi:.9f}]")
    print(f"gap_mean={mean:.9f}, gap_variance={var:.9f}")
    print(f"posterior_mean={1/1002:.9f}, upper95={beta1_quantile(.95,1001):.9f}")
    print(f"posterior_target_probability={beta1_cdf(.0001,1001):.9f}")
    print("Analytic assertions passed.")

if __name__=="__main__":
    main()
