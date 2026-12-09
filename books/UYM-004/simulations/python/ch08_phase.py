from pathlib import Path
from fractions import Fraction
import csv

def main():
    assert 84_000_000//84==1_000_000
    assert Fraction(84*1000,84_000_000)==Fraction(1,1000)
    assert Fraction(84*50,84_000_000)==Fraction(1,20_000)
    assert ((4-65530)&65535)==10
    assert Fraction(2**24,168_000_000)*1000>99
    assert Fraction(20,1_000_000)*3600==Fraction(72,1000)
    relative_release=1000
    rows=[]
    for k in range(1,1001):
        delay=(k-1)%4*20
        ideal=k*1000
        abs_start=ideal+delay
        rel_start=relative_release+delay
        rows.append((k,(abs_start-ideal)/1000,(rel_start-ideal)/1000))
        relative_release=rel_start+80+1000
    assert rows[-1]==(1000,.06,109.92),rows[-1]
    assert max(r[1] for r in rows)==.06
    out=Path(__file__).resolve().parents[1]/"data"
    out.mkdir(parents=True,exist_ok=True)
    with (out/"ch08_phase.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(("k","absolute_ms","relative_ms"))
        writer.writerows(rows)
    print("ch08: timer arithmetic and 1000-release phase experiment PASS",rows[-1])
if __name__=="__main__":
    main()
