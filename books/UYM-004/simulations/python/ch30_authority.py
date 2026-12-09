"""Independent event oracle and architecture-budget checks."""
from pathlib import Path
from fractions import Fraction as F
import csv
MASK=0xffffffff
def main():
    root=Path(__file__).resolve().parents[2]/"data"
    result=[]
    with (root/"ch30_events.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            sid,idx,t,k,local,ok,s,q,stamp,value=(int(row[n]) for n in ("scenario","event","t_us","kind","local_ok","verified","session","seq","stamp_us","target_ma"))
            if idx==0:
                mode=0;session=0;entry=0;next_seq=[0,0];records=[None,None];target=0
            age=lambda old:(t-(entry if old is None else old))&MASK
            expired=mode==2 and (age(records[0])>19900 or age(records[1])>30000)
            if not local or k==5 or expired:
                mode=3;records=[None,None];target=0
            elif mode==3:
                if k==6 and ok:mode=0;session=0;records=[None,None];target=0
            elif mode==0 and k==1 and ok and s:
                mode=1;session=s;next_seq=[0,0]
            elif mode==1 and k==2 and ok:
                mode=2;entry=t;records=[None,None];target=0
            elif mode==2 and ok and k in (3,4):
                channel=k-3
                valid=s==session and q==next_seq[channel] and q<MASK
                if channel==0:valid=valid and ((t-stamp)&MASK)<=19900 and -6000<=value<=6000
                if not valid:mode=3;records=[None,None];target=0
                else:
                    next_seq[channel]+=1;records[channel]=stamp if channel==0 else t
                    if channel==0:target=value
            permit=mode==2 and all(x is not None for x in records)
            result.append((sid,idx,t,mode,int(permit),target if permit else 0))
    assert len(result)==94
    assert sum(r[4] for r in result)==28
    assert all(r[4]==0 and r[5]==0 for r in result if r[3]!=2)
    by={(r[0],r[2]):r for r in result}
    assert by[1,19900][4]==1 and by[1,19901][3]==3
    assert by[2,30000][4]==1 and by[2,30001][3]==3
    assert by[4,7003][4:]==(1,-6000)
    assert by[5,6003][3:]==(3,0,0)
    assert by[8,20000][4]==1 and by[8,20001][3]==3
    assert by[9,19904][4]==1 and by[9,19905][3]==3
    assert sum([32,192,192,16,16,64])==512
    assert 19900+1000+100+50+150==21200
    assert 20000-1000-100-50-150==18700
    assert F(3,5)/F(5,1000)*60==7200
    assert F(3,5)*F(212,10000)*1000+F(3,5)**2/10*1000==F(4872,100)
    with (root/"ch30_authority.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(["scenario","event","t_us","mode","permit","target_ma"]);w.writerows(result)
    print("ch30 PASS: 13 scenarios, 94 events; architecture budgets")
if __name__=="__main__":main()
