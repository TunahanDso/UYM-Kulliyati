from fractions import Fraction as F
from pathlib import Path
import csv

# Abstract candidates, not measured products.
CANDIDATES = {
    "A": (8,64,70,400,False),
    "B": (128,512,14,120,True),
    "C": (128,512,14,120,True),
    "D": (512000,8192,None,None,None),
    "E": (256,1024,11,100,True),
}
SCORES = {
    "B": tuple(map(F,("0.8","0.4","0.9","0.9"))),
    "C": tuple(map(F,("0.8","1","0.5","0.5"))),
    "E": tuple(map(F,("1","0.6","0.8","0.6"))),
}
def gate(c):
    ram,flash,inner,outer,io=c
    checks=[ram>=88,flash>=432,
            None if inner is None else inner<=50,
            None if outer is None else outer<=1000,io]
    return "FAIL" if False in checks else ("UNKNOWN" if None in checks else "PASS")

def score(name,alpha):
    weights=(F(7,15)*(1-alpha),alpha,F(4,15)*(1-alpha),F(4,15)*(1-alpha))
    assert sum(weights)==1
    return sum(a*b for a,b in zip(SCORES[name],weights))

def main():
    gates={k:gate(v) for k,v in CANDIDATES.items()}
    assert gates=={"A":"FAIL","B":"PASS","C":"PASS","D":"UNKNOWN","E":"PASS"}
    assert gate((8,512,None,None,None))=="FAIL"
    assert [score(k,F(1,4)) for k in "BCE"]==[F(74,100),F(73,100),F(78,100)]
    assert score("C",F(1,3))==score("E",F(1,3))
    assert score("B",F(16,61))==score("C",F(16,61))
    assert max(SCORES,key=lambda k:score(k,F(2,5)))=="C"
    assert 168_000_000//20_000==8400
    assert 168_000_000//40_000==4200
    assert 2048*4*60==491520
    assert F(10,8192)*1000==F(625,512)
    assert 3+2+14+1==20
    out=Path(__file__).resolve().parents[1]/"data"
    out.mkdir(parents=True,exist_ok=True)
    with (out/"ch03_scores.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(("alpha","B","C","E"))
        for i in range(101):
            a=F(i,100)
            w.writerow((float(a),*(float(score(k,a)) for k in "BCE")))
    print("ch03: hard gates, exact score crossings, PWM and encoder PASS",gates)
if __name__=="__main__":
    main()
