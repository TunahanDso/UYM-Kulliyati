"""Ideal constant-speed delay and constant-deceleration stop."""
from pathlib import Path
import csv
from fractions import Fraction
import math

def fmt(n):
    whole,frac=divmod(n,1000000)
    return f"{whole}.{frac:06d}"

def main():
    root=Path(__file__).resolve().parents[2]/"data"
    root.mkdir(parents=True,exist_ok=True)
    with (root/"ch22_stopping.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["speed_mm_s","delay_mm","brake_mm","distance_mm"])
        for v in range(0,601,10):
            delay=v*21200
            brake=100*v*v
            assert Fraction(delay,1000000)==v*Fraction(212,10000)
            assert Fraction(brake,1000000)==Fraction(v*v,2*5000)
            w.writerow([v,fmt(delay),fmt(brake),fmt(delay+brake)])
    assert delay+brake==48720000
    a,t,d=5,.0212,.03
    vmax=-a*t+math.sqrt((a*t)**2+2*a*d)
    assert .451<vmax<.453
    assert abs(vmax*t+vmax*vmax/(2*a)-d)<1e-12
    assert Fraction(2,1)/Fraction(9,10)<Fraction(5,2)
    assert Fraction(8,1)/Fraction(11,10)>7
    print("ch22 PASS: 61 exact stop-distance points, window and inverse checks")

if __name__=="__main__":
    main()
