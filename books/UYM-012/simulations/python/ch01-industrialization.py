"""Reproduce UYM-012 chapter 1 arithmetic; illustrative data only."""
import math

def lot(n, a, r, b, fixed, normal, rework, scrap, salvage=0):
    if not (n > 0 and a >= 0 and 0 <= b <= r and a+r <= n):
        raise ValueError("inconsistent counts")
    g = a+b
    if g == 0:
        raise ValueError("no good units")
    s = n-g
    total = fixed+normal*n+rework*r+(scrap-salvage)*s
    return g, s, a/n, g/n, total, total/g

a=lot(100,82,15,12,20000,4000,600,100)
b=lot(100,95,4,3,20000,4000,600,100)
c=lot(120,99,18,14,18000,3500,500,80,20)
assert a[:2] == (94,6) and a[4] == 429600
assert b[:2] == (98,2) and b[4] == 422600
assert c[:2] == (113,7) and c[4] == 447420
assert math.ceil(120000/(a[5]-b[5])) == 466
assert math.ceil(math.log(.05)/math.log(.99)) == 299
for name, row in (("baseline",a),("improved",b),("exercise",c)):
    print(name, row)
for n in (1,30,50,100,299):
    print(n, 1-.05**(1/n))
