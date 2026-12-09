"""UYM-009 chapter 2: standard-library analytical and Monte Carlo lab."""
import math
import random
import csv
import sys

def binary_entropy(p):
    if not 0 <= p <= 1:
        raise ValueError("probability outside [0,1]")
    return -sum(x*math.log2(x) for x in (p,1-p) if x)

def capacity(bandwidth, snr_db):
    return bandwidth*math.log2(1+10**(snr_db/10))

def packet_error(p, length):
    if p == 1:
        return float(length>0)
    return -math.expm1(length*math.log1p(-p))

def quantize(v, lo, hi, bits):
    if not lo <= v < hi:
        raise ValueError("input outside model range")
    q=(hi-lo)/2**bits
    index=min(2**bits-1,int((v-lo)/q))
    return lo+(index+.5)*q

def main():
    assert binary_entropy(0)==binary_entropy(1)==0
    assert binary_entropy(.5)==1
    assert math.isclose(binary_entropy(.01),.08079313589591118)
    assert math.isclose(capacity(1e6,20),6658211.482751795)
    assert math.isclose(packet_error(1e-6,800),.0007996804849966637,rel_tol=1e-7)
    assert packet_error(0,800)==0 and packet_error(1,800)==1
    assert all(abs(math.cos(2*math.pi*900*k/1000)-math.cos(2*math.pi*100*k/1000))<1e-10 for k in range(100))
    q=10/4096
    assert all(abs(quantize(v,0,10,12)-v)<=q/2+1e-12 for v in (0,.001,1,5,9.999))
    rng=random.Random(9002)
    p=.01
    n=200000
    observed=sum(rng.random()<p for _ in range(n))/n
    sigma=math.sqrt(p*(1-p)/n)
    assert abs(observed-p)<5*sigma
    writer=csv.writer(sys.stdout)
    writer.writerow(["metric","value","unit"])
    writer.writerows([("entropy_alarm",binary_entropy(p),"bit/symbol"),("bsc_capacity",1-binary_entropy(p),"bit/use"),("awgn_capacity",capacity(1e6,20),"bit/s"),("adc_step",q,"V"),("packet_error",packet_error(1e-6,800),"probability"),("monte_carlo_ber",observed,"probability"),("ber_sigma",sigma,"probability")])
if __name__=="__main__":
    main()
