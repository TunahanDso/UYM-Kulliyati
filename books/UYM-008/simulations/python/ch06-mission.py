"""Small exact mission-selection model, not a safety controller."""
from dataclasses import dataclass, replace
from itertools import permutations

@dataclass(frozen=True)
class Task:
    name: str
    duration: int
    energy: int
    value: int
    deadline: int
    predecessors: tuple = ()

TASKS=(Task("A",4,12,8,12),Task("B",6,18,13,10,("A",)),
       Task("C",5,15,12,9),Task("D",3,9,6,12))

def validate(tasks):
    by={t.name:t for t in tasks}
    if len(by)!=len(tasks): raise ValueError("duplicate task")
    if any(t.duration<=0 or t.energy<0 or t.deadline<0 or
           not set(t.predecessors)<=by.keys() for t in tasks):
        raise ValueError("invalid task")
    done=set()
    while len(done)<len(tasks):
        ready={t.name for t in tasks if t.name not in done and set(t.predecessors)<=done}
        if not ready: raise ValueError("dependency cycle")
        done.update(ready)

def solve(tasks,energy,window=12,return_energy=10,reserve=8):
    validate(tasks)
    if min(energy,window,return_energy,reserve)<0: raise ValueError("negative budget")
    budget=energy-return_energy-reserve
    if budget<0: return None
    best=((),0,0,0) # order, time, energy, value
    def key(r): return (-r[3],r[1],r[2],r[0])
    def visit(order,time,used,value):
        nonlocal best
        r=(order,time,used,value)
        if key(r)<key(best): best=r
        for t in tasks:
            if t.name in order or not set(t.predecessors)<=set(order): continue
            nt,ne=time+t.duration,used+t.energy
            if nt<=min(window,t.deadline) and ne<=budget:
                visit(order+(t.name,),nt,ne,value+t.value)
    visit((),0,0,0)
    return best

def brute(tasks,energy,window=12):
    if energy<18: return None
    candidates=[]
    for k in range(len(tasks)+1):
        for seq in permutations(tasks,k):
            names=[];time=used=value=0
            for t in seq:
                time+=t.duration;used+=t.energy;value+=t.value
                if not set(t.predecessors)<=set(names) or time>min(window,t.deadline) or used>energy-18:
                    break
                names.append(t.name)
            else: candidates.append((tuple(names),time,used,value))
    return min(candidates,key=lambda r:(-r[3],r[1],r[2],r[0]))

def main():
    assert solve(TASKS,51)==(("A","B"),10,30,21)
    assert solve(TASKS,45)==(("A","C"),9,27,20)
    assert solve(TASKS,17) is None
    assert solve(TASKS,18)==((),0,0,0)
    late=tuple(replace(t,deadline=9) if t.name=="B" else t for t in TASKS)
    assert solve(late,51)==(("A","C"),9,27,20)
    for e in range(18,81):
        for w in range(0,16):
            assert solve(TASKS,e,w)==brute(TASKS,e,w)
    try: validate((Task("A",1,1,1,1,("B",)),Task("B",1,1,1,1,("A",))))
    except ValueError: pass
    else: raise AssertionError("cycle accepted")
    print("51 Wh:",solve(TASKS,51),"45 Wh:",solve(TASKS,45))
    print("PASS: exact search vs brute force, 1008 budget/window cases, boundary and cycle checks")

if __name__=="__main__": main()
