"""Independent discrete host loop oracle; not physical motor/HIL."""
from pathlib import Path
import csv

def run(scenario,mutation=0):
    mode=0
    stamp=None
    armed_at=0
    current=0
    output=[]
    for t in range(81):
        powered=not (scenario==3 and 20<=t<30)
        healthy=not (scenario in (2,5) and t==20)
        explicit=t in (0,40)
        candidate=t%10==0 and not (scenario in (1,4) and t>=20)
        if not powered:
            mode=0
            stamp=None
        elif mode==2:
            if mutation==2 and explicit:
                mode=1
                stamp=t if candidate else None
                armed_at=t
        elif not healthy or (mode==1 and t-(armed_at if stamp is None else stamp)>(20 if mutation==1 else 19)):
            mode=2
            stamp=None
        else:
            if mode==0 and (explicit or mutation==3):
                mode=1
                stamp=None
                armed_at=t
            if mode==1 and candidate:
                stamp=t
        target=1000 if mode==1 and stamp is not None else 0
        delta=target-current
        current+=(abs(delta)//4)*(1 if delta>=0 else -1)
        output.append((scenario,t,mode,target,current))
    return output

def main():
    all_rows=[row for s in range(6) for row in run(s)]
    assert len(all_rows)==486
    for s in (1,4):
        assert run(s)[29][3]==1000 and run(s)[30][2:4]==(2,0)
    for s in (2,5):
        assert run(s)[20][2:4]==(2,0) and run(s)[40][2:4]==(2,0)
    assert run(3)[20][2:4]==(0,0) and run(3)[39][2:4]==(0,0) and run(3)[40][2:4]==(1,1000)
    assert run(0)[80][4]==997
    assert all(run(s,m)!=run(s) for m,s in [(1,1),(2,2),(3,3)])
    root=Path(__file__).resolve().parents[2]/"data"
    with (root/"ch28_closed_loop.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["scenario","t","mode","target","current"])
        w.writerows(all_rows)
    print("ch28 PASS: 486 reference rows, six scenarios, three detected mutations")
if __name__=="__main__":main()
