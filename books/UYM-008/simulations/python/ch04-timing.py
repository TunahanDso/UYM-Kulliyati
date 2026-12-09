"""Educational fixed-priority timing model; integer milliseconds."""
from dataclasses import dataclass
from math import ceil, isclose, isfinite

@dataclass(frozen=True)
class Task:
    name: str
    T: int
    C: int
    D: int
    B: int = 0

TASKS = [Task("control",10,1,10),Task("sense",20,2,20),
         Task("plan",50,5,50),Task("mission",100,12,100)]

def response(tasks):
    out={}
    for i,t in enumerate(tasks):
        if not 0<t.D<=t.T or t.C<=0 or t.B<0:
            raise ValueError("invalid constrained-deadline task")
        w=t.C+t.B
        while w<=t.D:
            nxt=t.C+t.B+sum(ceil(w/h.T)*h.C for h in tasks[:i])
            if nxt==w:
                break
            w=nxt
        out[t.name]=(w,w<=t.D)
    return out

def simulate(tasks,horizon):
    if any(t.B for t in tasks):
        raise ValueError("simulation does not model locks")
    pending=[]
    maxima={t.name:0 for t in tasks}
    misses=[]
    for now in range(horizon):
        for i,t in enumerate(tasks):
            if now%t.T==0:
                pending.append([i,now,t.C])
        if pending:
            job=min(pending,key=lambda j:(j[0],j[1]))
            job[2]-=1
            if job[2]==0:
                t=tasks[job[0]]
                r=now+1-job[1]
                maxima[t.name]=max(maxima[t.name],r)
                if r>t.D: misses.append((t.name,job[1],r))
                pending.remove(job)
    for i,r,remaining in pending:
        if r+tasks[i].D<=horizon:
            misses.append((tasks[i].name,r,None))
    return maxima,misses

def age_upper(measured,em,eu):
    if not all(isfinite(x) for x in (measured,em,eu)) or min(em,eu)<0:
        raise ValueError("invalid clock bound")
    upper=measured+em+eu
    return None if upper<0 else upper

def distance(delay_ms,v=2.,a=1.5,m=.3):
    return v*delay_ms/1000+v*v/(2*a)+m

def main():
    r=response(TASKS)
    assert list(r.values())==[(1,True),(3,True),(8,True),(24,True)]
    observed,miss=simulate(TASKS,200)
    assert not miss and observed=={k:v[0] for k,v in r.items()}
    assert isclose(sum(t.C/t.T for t in TASKS),.42)
    assert .42<4*(2**.25-1)
    assert not response([Task("impossible",20,5,3)])["impossible"][1]
    assert simulate([Task("impossible",20,5,3)],40)[1]
    assert isclose(age_upper(19.5,.6,.4),20.5)
    assert age_upper(-2,.5,.5) is None
    full=20+3+50+8+10+1+15
    fast=20+3+10+1+15
    assert (full,fast)==(107,49)
    assert isclose(distance(full)-distance(fast),.116)
    assert isclose(distance(full),1.8473333333333333)
    print("RTA:",r,"observed:",observed,"deadline misses:",miss)
    print(f"Chain {full} ms, fast {fast} ms; distances {distance(full):.6f}, {distance(fast):.6f} m")
    print("PASS: timing, deadline, age and stopping assertions")

if __name__=="__main__": main()
