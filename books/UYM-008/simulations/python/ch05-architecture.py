"""Common graph experiment, not a physical safety controller."""
from collections import deque
from math import isfinite

NODES={"S":(0,0),"A":(1,0),"B":(0,1),"C":(1,1),"D":(2,1),"G":(2,0)}
def edge(a,b):
    return frozenset((a,b))
NOMINAL={edge(a,b) for a,b in [("S","A"),("A","G"),("S","B"),("B","C"),("C","D"),("D","G")]}
ACTUAL=NOMINAL-{edge("A","G")}

def neighbors(node,edges):
    return sorted(next(iter(e-{node})) for e in edges if node in e)

def bfs(start,goal,edges):
    q=deque([[start]])
    seen={start}
    while q:
        path=q.popleft()
        if path[-1]==goal:
            return path
        for n in neighbors(path[-1],edges):
            if n not in seen:
                seen.add(n)
                q.append(path+[n])
    return None

def heuristic(n):
    return sum(abs(x-y) for x,y in zip(NODES[n],NODES["G"]))

def run(mode,limit=12):
    if mode not in {"reactive","deliberative","hybrid","oracle"}:
        raise ValueError("invalid architecture")
    model=set(ACTUAL if mode=="oracle" else NOMINAL)
    pos="S"; path=[pos]; rejected=0
    plan=bfs(pos,"G",model)
    for tick in range(1,limit+1):
        if mode=="reactive":
            choices=neighbors(pos,ACTUAL)
            nxt=min(choices,key=lambda n:(heuristic(n),n)) if choices else None
        else:
            nxt=plan[1] if plan and len(plan)>1 else None
        if nxt is None:
            return path,rejected,tick-1,False
        if edge(pos,nxt) not in ACTUAL:
            rejected+=1
            if mode!="hybrid":
                return path,rejected,tick,False
            model.remove(edge(pos,nxt))
            plan=bfs(pos,"G",model)
            continue
        pos=nxt
        path.append(pos)
        if mode!="reactive":
            plan=plan[1:]
        if pos=="G":
            return path,rejected,tick,True
    return path,rejected,limit,False

def permit(now,expires,delay,plan_epoch,world_epoch,healthy,authorized):
    if not all(isfinite(x) for x in (now,expires,delay)) or delay<0:
        return False
    return (now+delay<=expires and plan_epoch==world_epoch and healthy and authorized)

def main():
    expected={"reactive":(12,0,12,False),"deliberative":(1,1,2,False),
              "hybrid":(6,1,7,True),"oracle":(4,0,4,True)}
    for mode,want in expected.items():
        path,rejected,ticks,success=run(mode)
        assert (len(path)-1,rejected,ticks,success)==want
        assert all(edge(a,b) in ACTUAL for a,b in zip(path,path[1:]))
        print(mode,path,"meters",len(path)-1,"rejected",rejected,"ticks",ticks,"goal",success)
    assert run("hybrid")[0]==["S","A","S","B","C","D","G"]
    assert bfs("S","G",ACTUAL-{edge("B","C")}) is None
    assert permit(110,120,10,2,2,True,True)
    assert not permit(118,120,5,2,2,True,True)
    assert not permit(100,120,5,1,2,True,True)
    assert not permit(100,120,5,2,2,False,True)
    assert not permit(100,120,5,2,2,True,False)
    assert not permit(float("nan"),120,5,2,2,True,True)
    print("PASS: common graph, rejected edges, no-path and plan-contract checks")
if __name__=="__main__": main()
