"""UYM-009 ch01: normalized scalar plant, exact integer sample delay."""
import cmath
import csv
import sys

def run(gain, delay, steps=80):
    x = {-1: 1.0, 0: 1.0}
    for k in range(steps):
        x[k+1] = 1.2*x[k]-gain*x[k-delay]
    return [x[k] for k in range(steps+1)]

def rho(gain):
    d = cmath.sqrt(1.2**2-4*gain)
    return max(abs((1.2+d)/2),abs((1.2-d)/2))

def main():
    a,b,c=run(1.1,0),run(1.1,1),run(0.6,1)
    assert abs(a[1]-0.1)<1e-12
    assert abs(b[2]+0.98)<1e-12
    assert rho(1.1)>1>rho(0.6)
    assert abs(c[-1])<1e-6
    assert max(abs(x) for x in b[-10:])>1
    w=csv.writer(sys.stdout)
    w.writerow(["sample","no_delay","one_sample","retuned"])
    w.writerows(zip(range(len(a)),a,b,c))

if __name__=="__main__":
    main()
