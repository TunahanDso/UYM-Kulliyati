"""Exact ideal capacitor hold-up and power checks."""
from pathlib import Path
from fractions import Fraction as F
import csv

def fmt(n):
    whole,frac=divmod(n,1000000)
    return f"{whole}.{frac:06d}"

def main():
    root=Path(__file__).resolve().parents[2]/"data"
    root.mkdir(parents=True,exist_ok=True)
    with (root/"ch23_holdup.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["cap_uf","current_ms","power_ms"])
        for c in range(100,1001,50):
            cap=F(c,1000000)
            current=cap*(5-F(9,2))/F(1,10)
            power=cap*(25-F(81,4))/(2*F(1,2))
            assert current*10**9==5000*c
            assert power*10**9==4750*c
            w.writerow([c,fmt(c*5000),fmt(c*4750)])
    cap=F(470,1000000)
    assert cap*F(1,2)/F(1,10)*1000==F(235,100)
    assert cap*F(19,4)*1000==F(22325,10000)
    derated=cap*F(4,5)*(F(1,2)-F(1,10)*F(1,10))/F(1,10)
    assert derated*1000==F(18424,10000)
    assert F(3,20)*F(20,1000000)/F(22,1000000)==F(3,22)
    assert F(1,10)*10+F(9,10)*F(1,10)==F(109,100)
    print("ch23 PASS: 19 exact hold-up points and energy/derating checks")

if __name__=="__main__":
    main()
