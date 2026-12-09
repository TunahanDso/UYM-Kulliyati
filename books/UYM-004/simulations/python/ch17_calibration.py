"""Synthetic calibration and independent rational reference."""
from pathlib import Path
from fractions import Fraction
import csv
import math

def main():
    root=Path(__file__).resolve().parents[2]/"data"
    root.mkdir(parents=True,exist_ok=True)
    a=Fraction(8000,3056-1056)
    assert a==4 and -4000-a*1056==-8224
    accepted=0
    for q in (-100,0,250,750,850):
        for code in range(4096):
            exact=4*(Fraction(code-2056)-Fraction(q-250,50))
            n=100*(code-2056)-2*(q-250)
            assert exact==Fraction(n,25)
            if 0<code<4095 and abs(exact)<=6000:
                rounded=round(exact)
                assert abs(rounded-exact)<Fraction(1,2)
                accepted+=1
    assert accepted==15005
    with (root/"ch17_calibration.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["code","reference25","corrected75"])
        for c in range(1056,3057,100):
            w.writerow([c,4*(c-2056),4*(c-2066)])
    u=math.sqrt(16/12+9+4+25+.64)
    assert 6.32<u<6.33
    print(f"ch17 PASS: 20480 cases, {accepted} accepted, u={u:.6f} mA")

if __name__=="__main__":
    main()
