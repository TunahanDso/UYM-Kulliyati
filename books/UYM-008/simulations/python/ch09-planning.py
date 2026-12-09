"""Finite STRIPS + bounded integer resources; educational only."""
from dataclasses import dataclass, replace
from heapq import heappush, heappop
from itertools import count

@dataclass(frozen=True)
class Action:
    name: str
    pre: frozenset
    add: frozenset
    delete: frozenset
    energy: int
    minutes: int

def action(name, pre, add, delete, e, t):
    return Action(name, frozenset(pre.split()), frozenset(add.split()),
                  frozenset(delete.split()), e, t)

ACTIONS=(
    action("pick","at-s empty sample-s","loaded","empty sample-s",1,1),
    action("direct","at-s loaded","at-l","at-s",8,2),
    action("via-h","at-s loaded","at-h","at-s",3,3),
    action("h-to-l","at-h loaded","at-l","at-h",2,3),
    action("drop","at-l loaded","delivered empty","loaded",1,1))
INITIAL=frozenset(("at-s","empty","sample-s"))
GOAL=frozenset(("delivered",))

def valid_state(s):
    return (len(s & {"at-s","at-h","at-l"})==1 and
            len(s & {"empty","loaded"})==1 and
            len(s & {"sample-s","loaded","delivered"})==1)

def validate_actions(actions):
    if len({a.name for a in actions})!=len(actions):
        raise ValueError("duplicate actions")
    if any(a.add & a.delete or a.energy<0 or a.minutes<=0 for a in actions):
        raise ValueError("invalid action")

def solve(energy,minutes,actions=ACTIONS):
    validate_actions(actions)
    if min(energy,minutes)<0: raise ValueError("negative budget")
    serial=count()
    queue=[(0,0,next(serial),INITIAL,())]
    visited=set()
    while queue:
        e,t,_,s,plan=heappop(queue)
        key=(s,t,e)
        if key in visited: continue
        visited.add(key)
        if GOAL<=s: return plan,e,t
        for a in actions:
            if not a.pre<=s: continue
            ne,nt=e+a.energy,t+a.minutes
            if ne>energy or nt>minutes: continue
            nxt=(s-a.delete)|a.add
            if not valid_state(nxt): continue
            heappush(queue,(ne,nt,next(serial),nxt,plan+(a.name,)))
    return None

def verify(plan,energy,minutes):
    """Replay with explicit true-atom updates; independent of search."""
    if min(energy,minutes)<0: return False
    s=set(INITIAL); e=t=0
    by={a.name:a for a in ACTIONS}
    for name in plan:
        a=by.get(name)
        if a is None or any(p not in s for p in a.pre): return False
        for atom in a.delete: s.discard(atom)
        for atom in a.add: s.add(atom)
        e+=a.energy;t+=a.minutes
        if e>energy or t>minutes or not valid_state(s): return False
    return all(g in s for g in GOAL)

def main():
    checked=0
    for minutes in range(13):
        for energy in range(16):
            r=solve(energy,minutes)
            expected=7 if minutes>=8 and energy>=7 else 10 if minutes>=4 and energy>=10 else None
            assert (r[1] if r else None)==expected
            if r: assert verify(r[0],energy,minutes)
            checked+=1
    assert solve(10,6)==(("pick","direct","drop"),10,4)
    assert solve(10,8)==(("pick","via-h","h-to-l","drop"),7,8)
    assert solve(9,6) is None
    assert not verify(("drop",),20,20)
    assert not verify(("pick",),20,20)
    assert not verify(("pick","direct","drop"),9,6)
    try: solve(10,10,(replace(ACTIONS[0],delete=ACTIONS[0].add),))
    except ValueError: pass
    else: raise AssertionError("overlapping effects accepted")
    print("PASS:",checked,"budget pairs, plan replay and rejection tests")
if __name__=="__main__": main()
