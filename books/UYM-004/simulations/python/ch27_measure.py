"""Independent interval-based synthetic trace acceptance and capacity checks."""
from pathlib import Path
from itertools import product
from fractions import Fraction as F
import csv
def evaluate(s,b,d,u):
    times=(0,s,17,b,b+d,u)
    if sorted(times)!=list(times) or times[-1]>60:return 3
    # Express all four predicates as upper bounds, including negative setup.
    measured=(d,b-s,b+d,b+d-u)
    limits=(6,29,48,-2)
    if any(m-2>l for m,l in zip(measured,limits)):return 2
    if all(m+2<=l for m,l in zip(measured,limits)):return 0
    return 1
def main():
    rows=[[0]*4 for _ in range(11)]
    for s,b,d,u in product(range(12,15),range(17,45),range(11),range(49,52)):
        rows[d][evaluate(s,b,d,u)]+=1
    totals=[sum(r[i] for r in rows) for i in range(4)]
    assert totals==[1080,1132,467,93] and sum(totals)==2772
    assert evaluate(13,38,4,50)==0 and evaluate(13,38,6,50)==1 and evaluate(13,38,9,50)==2
    assert 6*16*20000==1920000
    assert F(255,120000)*1000==F(17,8)
    assert F(19200,92160)==F(5,24)
    assert F(144,168)==F(6,7)
    root=Path(__file__).resolve().parents[2]/"data"
    with (root/"ch27_trace.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(["duration_us","pass","inconclusive","fail","invalid"])
        for d,row in enumerate(rows):w.writerow([d,*row])
    print("ch27 PASS: 2772 synthetic traces, interval and bandwidth checks",totals)
if __name__=="__main__":main()
