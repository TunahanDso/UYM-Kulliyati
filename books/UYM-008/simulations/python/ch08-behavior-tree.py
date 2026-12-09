"""Small BT semantics and command-authority model; not a robot controller."""
from itertools import product

S,F,R="S","F","R"
STATUS=(S,F,R)

def sequence(values):
    return next((v for v in values if v!=S),S)

def selector(values):
    return next((v for v in values if v!=F),F)

def parallel(values,m):
    if not 1<=m<=len(values): raise ValueError("threshold")
    return S if values.count(S)>=m else F if values.count(F)>len(values)-m else R

def trace(bits,reactive,gate=True):
    """No reauthorization after reactive halt; no physical completion in horizon."""
    active=False
    revoked=False
    rows=[]
    for odd in bits:
        halt=False
        if reactive and not odd and active:
            halt=True; active=False; revoked=True
        if not revoked and not active and odd:
            active=True
        candidate=active and (odd or not reactive)
        applied=candidate and (odd or not gate)
        rows.append((odd,candidate,applied,halt))
    return rows

def handoff(state,event):
    if state=="ACTIVE" and event=="halt": return "HALTING"
    if state=="HALTING" and event=="ack": return "IDLE"
    if state=="HALTING" and event=="timeout": return "FAULT"
    if state=="IDLE" and event=="authorized_start": return "ACTIVE"
    return state

def main():
    for vs in product(STATUS,repeat=3):
        assert sequence(vs)==(vs[0] if vs[0]!=S else vs[1] if vs[1]!=S else vs[2])
        assert selector(vs)==(vs[0] if vs[0]!=F else vs[1] if vs[1]!=F else vs[2])
        for m in range(1,4):
            # Independent completion interval: running children can succeed or fail.
            lo=vs.count(S); hi=len(vs)-vs.count(F)
            assert parallel(vs,m)==(S if lo>=m else F if hi<m else R)
    bad=0
    for bits in product((False,True),repeat=6):
        for reactive in (False,True):
            rows=trace(bits,reactive)
            assert all(odd or not applied for odd,_,applied,_ in rows)
            if reactive: assert all(odd or not cand for odd,cand,_,_ in rows)
        bad+=any(not odd and applied for odd,_,applied,_ in trace(bits,False,False))
    assert bad==57
    bits=(True,True,False,False,True,True)
    mem,react=trace(bits,False),trace(bits,True)
    assert sum(not o and c for o,c,_,_ in mem)==2
    assert sum(h for _,_,_,h in react)==1
    assert [c for _,c,_,_ in react]==[True,True,False,False,False,False]
    assert handoff("ACTIVE","halt")=="HALTING"
    assert handoff("HALTING","authorized_start")=="HALTING"
    assert handoff("HALTING","ack")=="IDLE"
    assert handoff("HALTING","timeout")=="FAULT"
    assert handoff("FAULT","ack")=="FAULT"
    print("PASS: 135 node checks, 128 traces, handoff checks")
    print("Ungated mutant violation traces:",bad,"/64")
if __name__=="__main__": main()
