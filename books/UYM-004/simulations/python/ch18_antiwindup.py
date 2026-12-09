"""Integer ideal average-plant experiment; no hardware or safety claim."""
from pathlib import Path
import csv

def clip(x, lo, hi):
    return min(hi,max(lo,x))

def rnd(n,d):
    return (1 if n>=0 else -1)*((abs(n)+d//2)//d)

def step(e,z,limit,anti):
    assert -12000<=e<=12000 and -90000<=z<=90000 and 0<=limit<=900
    candidate=clip(z+e,-90000,90000)
    v=20*e+candidate
    s=100*limit
    if not anti or not ((v>s and e>0) or (v< -s and e<0)):
        z=candidate
    return z,rnd(clip(20*e+z,-s,s),100)

def main():
    root=Path(__file__).resolve().parents[2]/"data"
    root.mkdir(parents=True,exist_ok=True)
    ai=pi=az=pz=0
    with (root/"ch18_antiwindup.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["time_ms","target_ma","limit","aw_ma","plain_ma","aw_duty","plain_duty","aw_integral","plain_integral"])
        for k in range(240):
            target,lim=(6000,80) if k<120 else (0,900)
            az,ad=step(target-ai,az,lim,True)
            pz,pd=step(target-pi,pz,lim,False)
            w.writerow([f"{k/20:.2f}",target,lim,ai,pi,ad,pd,az,pz])
            if k==120:
                assert (ai,pi,ad,pd,az,pz)==(3831,3831,-805,95,-3831,86169)
            if k==239:
                assert (ai,pi,ad,pd,az,pz)==(0,12,0,0,-9,284)
            ai+=rnd(48*ad-ai,20)
            pi+=rnd(48*pd-pi,20)
            assert abs(ai)<=6000 and abs(pi)<=6000
    assert step(6000,0,80,True)==(0,80)
    assert step(-1000,90000,80,True)==(89000,80)
    print("ch18 PASS: 240 deterministic anti-windup comparison samples")

if __name__=="__main__":
    main()
