"""Q15 filter and scalar-measurement two-state Joseph estimator."""
from pathlib import Path
import csv
import math

def main():
    root=Path(__file__).resolve().parents[2]/"data"
    root.mkdir(parents=True,exist_ok=True)
    y=0
    ideal=0.0
    with (root/"ch19_filter.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["k","ideal","fixed"])
        for k in range(41):
            w.writerow([k,f"{ideal:.9f}",f"{y/32768:.9f}"])
            ideal+=.25*(.75-ideal)
            n=(24576-y)*8192
            y+=(1 if n>=0 else -1)*((abs(n)+16384)//32768)
    t=.001
    sa=500
    r=.000016
    b0=t*t/2
    b1=t
    q00,q01,q11=sa*sa*b0*b0,sa*sa*b0*b1,sa*sa*b1*b1
    pos=vel=p01=0.0
    p00=.01
    p11=10000.0
    noise=[-.004,.002,.004,-.002,0,.001,-.001]
    counts={"initial":1,"accepted":0,"missing":0,"rejected":0}
    with (root/"ch19_estimator.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["k","truth","position","velocity","error","p00","p11","status","nis"])
        w.writerow([0,"0.000000","0.000000","0.000000","0.000000","0.010000000","10000.000000000","initial","0.000000"])
        for k in range(1,201):
            pos+=t*vel
            p00=p00+2*t*p01+t*t*p11+q00
            p01+=t*p11+q01
            p11+=q11
            truth=k*.1
            status="missing"
            nis=0.0
            if not 80<=k<=109:
                z=truth+noise[k%7]+(.2 if k==130 else 0)
                nu=z-pos
                s=p00+r
                assert math.isfinite(s) and s>0
                nis=nu*nu/s
                if nis<=9:
                    k0,k1=p00/s,p01/s
                    aa=1-k0
                    pos+=k0*nu
                    vel+=k1*nu
                    n00=aa*aa*p00+k0*k0*r
                    n01=aa*(p01-k1*p00)+k0*k1*r
                    n11=p11-2*k1*p01+k1*k1*p00+k1*k1*r
                    p00,p01,p11=n00,n01,n11
                    status="accepted"
                else:
                    status="rejected"
            assert all(math.isfinite(v) for v in (pos,vel,p00,p01,p11))
            assert p00>=0 and p11>=0 and p00*p11-p01*p01>=-1e-12
            if k==130:
                assert status=="rejected" and nis>9
            if k==79:
                before=p00
            if k==109:
                assert p00>before
            counts[status]+=1
            w.writerow([k,f"{truth:.6f}",f"{pos:.6f}",f"{vel:.6f}",f"{pos-truth:.6f}",f"{p00:.9f}",f"{p11:.9f}",status,f"{nis:.6f}"])
    assert counts=={"initial":1,"accepted":169,"missing":30,"rejected":1}
    assert abs(vel-100)<.5
    print("ch19 PASS: 41 filter points, 201 estimator samples")

if __name__=="__main__":
    main()
