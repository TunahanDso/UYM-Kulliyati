"""Educational lifetime models; all parameters are illustrative."""
import argparse
import math
import random
import statistics

RATES=(4e-4,2e-5,1e-4)
CUTS=(100.,5000.)

def cumulative(t):
    if t<0: raise ValueError("negative age")
    return RATES[0]*min(t,CUTS[0])+RATES[1]*min(max(t-CUTS[0],0),CUTS[1]-CUTS[0])+RATES[2]*max(t-CUTS[1],0)

def survival(t):
    return math.exp(-cumulative(t))

def conditional(s,t):
    if min(s,t)<0: raise ValueError("negative time")
    return math.exp(-(cumulative(s+t)-cumulative(s)))

def inverse_h(z):
    if z<0: raise ValueError("negative cumulative hazard")
    a=RATES[0]*CUTS[0]
    b=RATES[1]*(CUTS[1]-CUTS[0])
    if z<=a: return z/RATES[0]
    if z<=a+b: return CUTS[0]+(z-a)/RATES[1]
    return CUTS[1]+(z-a-b)/RATES[2]

def mean_life():
    t1,t2=CUTS
    return -math.expm1(-RATES[0]*t1)/RATES[0]+survival(t1)*(-math.expm1(-RATES[1]*(t2-t1)))/RATES[1]+survival(t2)/RATES[2]

def mix_h(t,w=.2,a=.001,b=.00001):
    # Stable relative weights (a>=b in this example).
    wa=w*math.exp(-(a-b)*t)
    return (wa*a+(1-w)*b)/(wa+1-w)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--samples",type=int,default=200000)
    p.add_argument("--seed",type=int,default=6010)
    args=p.parse_args()
    if args.samples<2: p.error("at least two samples")
    assert math.isclose(cumulative(6000),.238)
    assert math.isclose(conditional(5000,1000),math.exp(-.1))
    for t in (0,50,100,1000,5000,6000,100000):
        assert math.isclose(inverse_h(cumulative(t)),t,abs_tol=1e-9)
    b10=inverse_h(-math.log1p(-.1))
    assert math.isclose(survival(b10),.9)
    assert mix_h(10000)<mix_h(0)
    rng=random.Random(args.seed)
    data=[inverse_h(-math.log1p(-rng.random())) for _ in range(args.samples)]
    phat=sum(x>6000 for x in data)/len(data)
    se=math.sqrt(phat*(1-phat)/len(data))
    print(f"seed={args.seed}, samples={args.samples}")
    print(f"R6000={survival(6000):.9f}, empirical={phat:.9f}, SE={se:.9f}")
    print(f"MTTF={mean_life():.6f}, empirical_mean={statistics.mean(data):.6f}, mean_SE={statistics.stdev(data)/math.sqrt(len(data)):.6f}")
    print(f"B10={b10:.6f}, conditional_5000_1000={conditional(5000,1000):.9f}")
    print(f"mixture_h0={mix_h(0):.12f}, mixture_h10000={mix_h(10000):.12f}")
    print("Analytic assertions passed. No product acceptance.")

if __name__=="__main__":
    main()
