"""Robust synthetic mission trade study and fail-closed evidence audit.
No physical or functional-safety acceptance is performed.
"""
import csv, itertools, math
from pathlib import Path

DIST=1000.; LIMITS=(3000.,85.,6.,40.) # s, Wh chemical, A, V
A=4*math.pi*.0004*(12/(2*.02))**1.5/.8
SCENARIOS=list(itertools.product((.4,.8),(1.,1.2),(25.,35.),(42.,48.),(.12,.18)))
NOM=(.4,1.,25.,48.,.12)

def mission(go,back,s):
    c,drag,aux,voc,r=s
    if back<=c:return None
    t=e=peak=heat=terminal=0.;vmin=math.inf
    for speed,ground in ((go,go+c),(back,back-c)):
        p=aux+A*drag**1.5*speed**3
        disc=voc*voc-4*r*p
        if disc<=0:return None
        i=2*p/(voc+math.sqrt(disc));v=voc-r*i;dt=DIST/ground
        t+=dt;e+=voc*i*dt/3600;heat+=r*i*i*dt/3600;terminal+=p*dt/3600
        peak=max(peak,i);vmin=min(vmin,v)
        assert abs(v*i-p)<1e-9
    assert abs(e-heat-terminal)<1e-9
    return t,e,peak,vmin

def accepted(x):
    return x is not None and x[0]<=LIMITS[0] and x[1]<=LIMITS[1] and x[2]<=LIMITS[2] and x[3]>=LIMITS[3]

def scan(step):
    rows=[];speeds=[k/100 for k in range(50,201,step)]
    for go,back in itertools.product(speeds,repeat=2):
        nominal=mission(go,back,NOM)
        if not accepted(nominal):continue
        cases=[mission(go,back,s) for s in SCENARIOS]
        ok=all(accepted(x) for x in cases)
        worst=None if any(x is None for x in cases) else (max(x[0] for x in cases),max(x[1] for x in cases),max(x[2] for x in cases),min(x[3] for x in cases))
        rows.append((go,back,nominal,worst,ok))
    valid=[x for x in rows if x[4]]
    return rows,min(rows,key=lambda x:x[2][1]),min(valid,key=lambda x:x[3][1])

def gate(records,required):
    # Missing, duplicate, wrong baseline or non-passing evidence blocks release.
    for req,kind,baseline in required:
        matches=[r for r in records if r[0]==req and r[1]==kind]
        if len(matches)!=1 or matches[0][2:]!=(baseline,'PASS'):return False
    return True

def main():
    coarse,cn,cr=scan(5);rows,n,r=scan(2)
    assert r[4] and not n[4] and r[3][1]<=cr[3][1]+.5
    print('scenarios',len(SCENARIOS),'coarse nominal candidates',len(coarse),'fine nominal candidates',len(rows),'robust',sum(x[4] for x in rows))
    print('nominal optimum',n,'robust optimum',r,'coarse robust',cr)
    req=[('E-01','model','v1'),('C-01','HIL','v1'),('S-01','physical','v1')]
    model=[('E-01','model','v1','PASS')]
    complete=model+[('C-01','HIL','v1','PASS'),('S-01','physical','v1','PASS')]
    assert gate(model,req[:1]) and not gate(model,req)
    assert gate(complete,req) # fictional positive fixture, not evidence
    for i in range(len(complete)):
        assert not gate(complete[:i]+complete[i+1:],req)
        for value in ('FAIL','PENDING','STALE'):
            modified=complete[:];modified[i]=(*modified[i][:3],value);assert not gate(modified,req)
        modified=complete[:];modified[i]=(*modified[i][:2],'v0','PASS');assert not gate(modified,req)
        assert not gate(complete+[complete[i]],req)
    print('release actual model-only fixture',gate(model,req),'fictional full fixture',gate(complete,req))
    out=Path(__file__).resolve().parents[1]/'data';out.mkdir(parents=True,exist_ok=True)
    with (out/'ch32-trade.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('go_m_s','return_m_s','nominal_s','nominal_Wh','nominal_A','nominal_Vmin','worst_s','worst_Wh','worst_A','worst_Vmin','robust_pass'))
        for go,back,nom,worst,ok in rows:w.writerow((go,back,*nom,*(worst or ('',)*4),int(ok)))
    print('PASS: corner feasibility, energy balance, grid comparison and evidence rejection')
if __name__=='__main__':main()
