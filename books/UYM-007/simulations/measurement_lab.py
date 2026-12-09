"""UYM-007 foundations: synthetic, deterministic standard-library checks."""
import math
import random
import statistics

def close(a, b, tol):
    assert abs(a-b) <= tol, (a,b,tol)

def range_model(x, y):
    return math.hypot(4-x, 6-y)

def main():
    eps = 1e-5
    close((range_model(1+eps,2)-range_model(1-eps,2))/(2*eps), -.6, 1e-8)
    close((range_model(1,2+eps)-range_model(1,2-eps))/(2*eps), -.8, 1e-8)
    close(1.5*.12+1.5**2/(2*1.2)+.2, 1.3175, 1e-12)
    values = [10.01,10.03,9.99,10.02,10.00]
    close(statistics.mean(values),10.01,1e-12)
    close(statistics.variance(values),.00025,1e-12)
    rng = random.Random(7002)
    n = 100000
    for rho in (0.,.5):
        c = rho*.1*.2
        w = (.04-c)/(.01+.04-2*c)
        theory = w*w*.01+(1-w)**2*.04+2*w*(1-w)*c
        errors = []
        for _ in range(n):
            a,b = rng.gauss(0,1),rng.gauss(0,1)
            errors.append(w*.1*a+(1-w)*.2*(rho*a+math.sqrt(1-rho*rho)*b))
        observed = statistics.variance(errors)
        close(observed,theory,.03*theory)
        print(f"rho={rho}: weight={w:.4f} theory={theory:.6f} observed={observed:.6f}")
    close(800*.12/24,4.,1e-12)
    close(800*.12*.5/24**2,1/12,1e-12)
    print("All synthetic foundations checks passed.")
if __name__ == "__main__":
    main()
