"""Independent interval oracle and ideal metrology examples."""
from pathlib import Path
from fractions import Fraction as F
import csv
import statistics

def classify(m,u):
    lo,hi=m-u,m+u
    if lo>=-5000 and hi<=5000:return 0
    if lo>5000 or hi< -5000:return 2
    return 1
def main():
    rows=[];tot=[0,0,0]
    for u in range(0,2001,250):
        c=[0,0,0]
        for m in range(-7000,7001,100):
            v=classify(m,u);c[v]+=1;tot[v]+=1
        rows.append([u,*c])
    assert tot==[725,360,184] and sum(tot)==1269
    assert [classify(4000,1000),classify(4500,1000),classify(-6500,1000)]==[0,1,2]
    f=[1,2,0,1,1];r=[-3,-2,-4,-3,-3]
    assert statistics.mean(f)==1 and statistics.mean(r)==-3
    assert statistics.variance(f)==statistics.variance(r)==.5
    assert max(map(abs,f+r))==4
    v,a,d=F(3,5),F(5),F(3,10)
    assert 2*v/a+(d-v*v/a)/v==F(62,100)
    assert F(115,10**7)*300*1000==F(345,100)
    assert F(5000,4096)==F(625,512)
    assert 8*3600*F(4,5)/180==128
    root=Path(__file__).resolve().parents[2]/"data"
    with (root/"ch29_acceptance.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(["uncertainty_nm","pass","inconclusive","fail"]);w.writerows(rows)
    print("ch29 PASS: 1269 interval cases, metrology and capacity examples",tot)
if __name__=="__main__":main()
