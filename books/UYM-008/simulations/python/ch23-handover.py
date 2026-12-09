"""Abstract human-autonomy authority state machine; not a physical controller."""
from itertools import product

MODES=("AUTO","PENDING","MANUAL","BACKUP","LOCKOUT")
OWNERS=dict(zip(MODES,("AC","AC","HUMAN","BC",None)))

def transition(mode,stop,backup_ok,normal_ok,request,ack,ready,fresh,rearm):
    if stop or not backup_ok: return "LOCKOUT"
    if mode=="LOCKOUT": return "BACKUP" if rearm and normal_ok and fresh else mode
    if mode=="BACKUP": return "AUTO" if rearm and normal_ok and fresh else mode
    if not normal_ok or not fresh: return "BACKUP"
    if mode=="AUTO": return "PENDING" if request else mode
    if mode=="PENDING": return "MANUAL" if ack and ready else mode
    return mode

def reference(mode,stop,backup_ok,normal_ok,request,ack,ready,fresh,rearm):
    table={
        "AUTO": ((not(normal_ok and fresh),"BACKUP"),(request,"PENDING")),
        "PENDING": ((not(normal_ok and fresh),"BACKUP"),(ack and ready,"MANUAL")),
        "MANUAL": ((not(normal_ok and fresh),"BACKUP"),),
        "BACKUP": ((rearm and normal_ok and fresh,"AUTO"),),
        "LOCKOUT": ((rearm and normal_ok and fresh,"BACKUP"),),
    }
    rules=((stop or not backup_ok,"LOCKOUT"),)+table[mode]+((True,mode),)
    return next(target for condition,target in rules if condition)

def gate(owner,epoch,last,source,cmd_epoch,seq,now,expiry):
    return owner is not None and source==owner and epoch==cmd_epoch and seq>last and now<expiry

def main():
    counts={m:0 for m in MODES};count=0;entries=0;mutant=0
    for m in MODES:
        for flags in product((False,True),repeat=8):
            stop,b,n,req,ack,ready,fresh,rearm=flags
            out=transition(m,*flags)
            assert out==reference(m,*flags)
            if stop or not b: assert out=="LOCKOUT"
            if out=="MANUAL" and m!="MANUAL":
                assert m=="PENDING" and b and n and ack and ready and fresh and not stop
                entries+=1
            if m=="LOCKOUT": assert out in ("LOCKOUT","BACKUP")
            if m in ("AUTO","PENDING","MANUAL") and b and not stop and not(n and fresh):
                assert out=="BACKUP"
            if m=="PENDING" and b and n and ack and not ready and fresh and not stop:
                assert out=="PENDING"
                mutant+=1
            count+=1;counts[out]+=1
    assert count==1280 and mutant>0
    gate_cases=0
    for mode,source,ep,seq,expiry in product(MODES,("AC","HUMAN","BC"),(6,7),(10,11),(100,101)):
        accepted=gate(OWNERS[mode],7,10,source,ep,seq,100,expiry)
        assert accepted==(source==OWNERS[mode] and ep==7 and seq==11 and expiry==101)
        gate_cases+=1
    assert gate_cases==120
    assert not gate("HUMAN",8,-1,"AC",7,999,100,101)
    assert gate("HUMAN",8,-1,"HUMAN",8,0,100,101)
    print("PASS",count,counts,"manual entries",entries,"ACK-only mutant",mutant,"gate",gate_cases)
if __name__=="__main__": main()
