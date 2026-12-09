"""Educational lifetime distribution comparison; hours, not product data."""
import math
import random
import statistics

MEAN=10000.
N=100000
SEED=7010

def scale(k):
    return MEAN/math.gamma(1+1/k)

def survival(t,k,eta):
    return math.exp(-(t/eta)**k)

def quantile(p,k,eta):
    return eta*(-math.log1p(-p))**(1/k)

def conditional(s,t,k,eta):
    return math.exp(-((s+t)/eta)**k+(s/eta)**k)

def main():
    rng=random.Random(SEED)
    u=[rng.random() for _ in range(N)]
    for k in (.5,1.,2.,3.):
        eta=scale(k)
        data=[quantile(x,k,eta) for x in u]
        phat=sum(x>5000 for x in data)/N
        analytic=survival(5000,k,eta)
        se=math.sqrt(analytic*(1-analytic)/N)
        assert abs(phat-analytic)<5*se
        assert math.isclose(survival(quantile(.1,k,eta),k,eta),.9)
        print(f'k={k:g} eta={eta:.6f} B10={quantile(.1,k,eta):.6f} R5000={analytic:.9f} empirical={phat:.9f} mean={statistics.mean(data):.6f} cond={conditional(5000,1000,k,eta):.9f}')
    assert math.isclose(conditional(5000,1000,1.,scale(1.)),math.exp(-.1))
    sigma=.6
    median=MEAN*math.exp(-sigma*sigma/2)
    q10=median*math.exp(sigma*statistics.NormalDist().inv_cdf(.1))
    logR=.5*math.erfc(math.log(5000/median)/(sigma*math.sqrt(2)))
    erlangR=math.exp(-1.5)*(1+1.5+1.5**2/2)
    print(f'lognormal median={median:.6f} B10={q10:.6f} R5000={logR:.9f}')
    print(f'Erlang shape=3 R5000={erlangR:.9f}')
    print('All assertions passed.')

if __name__=='__main__':
    main()
