"""Synthetic policy SIL, not a certified controller or hardware test."""
from dataclasses import dataclass
import math
import numpy as np

@dataclass(frozen=True)
class Frame:
    age: float
    range_m: float
    sigma_m: float
    speed: float
    primary: bool = True
    fallback: bool = True
    clock_ok: bool = True
    sequence_ok: bool = True


def limit(f, a=1.0, reaction=.2, margin=.5):
    vals=(f.age,f.range_m,f.sigma_m,f.speed,a,reaction,margin)
    if not all(math.isfinite(v) and v>=0 for v in vals) or a<=0:
        return 'HOLD',0.
    if not f.clock_ok or not f.sequence_ok or f.age>.25 or not(f.primary or f.fallback):
        return 'HOLD',0.
    clearance=f.range_m-2*f.sigma_m-margin
    if clearance<=0: return 'HOLD',0.
    tau=f.age+reaction
    # Rationalized positive root, avoiding cancellation for small clearance.
    cap=2*clearance/(tau+math.sqrt(tau*tau+2*clearance/a))
    state='NORMAL' if f.primary else 'DEGRADED'
    cap=min(cap,2. if state=='NORMAL' else .6)
    if f.speed>cap: return 'HOLD',0.
    return state,cap


def main():
    cases={
        'nominal':(Frame(.06,5,.1,.5),'NORMAL'),
        'primary lost':(Frame(.06,5,.1,.5,False),'DEGRADED'),
        'both lost':(Frame(.06,5,.1,.5,False,False),'HOLD'),
        'stale':(Frame(.26,5,.1,.5),'HOLD'),
        'clock reset':(Frame(.06,5,.1,.5,clock_ok=False),'HOLD'),
        'duplicate':(Frame(.06,5,.1,.5,sequence_ok=False),'HOLD'),
        'negative clearance':(Frame(.06,.6,.1,.5),'HOLD'),
        'overspeed':(Frame(.06,1.2,.1,1.5),'HOLD'),
        'nonfinite':(Frame(.06,float('nan'),.1,.5),'HOLD'),
    }
    for name,(f,expected) in cases.items():
        state,cap=limit(f);assert state==expected
        print(name,state,round(cap,6))
    rng=np.random.default_rng(7038); counts={'NORMAL':0,'DEGRADED':0,'HOLD':0}; max_excess=-math.inf
    for _ in range(50000):
        f=Frame(rng.uniform(0,.4),rng.uniform(0,12),rng.uniform(0,.6),rng.uniform(0,3),*(rng.random(4)>.1))
        state,cap=limit(f);counts[state]+=1
        if state=='HOLD': assert cap==0;continue
        assert f.clock_ok and f.sequence_ok and f.age<=.25 and (f.primary or f.fallback)
        excess=cap*(f.age+.2)+cap**2/2-(f.range_m-2*f.sigma_m-.5)
        max_excess=max(max_excess,excess)
        assert excess<=1e-12 and f.speed<=cap
    print('random cases',counts,'max inequality excess m',max_excess)
    # Time budget: fixed demonstrative records, not measurements.
    ages=np.array([.04,.06,.08,.11,.13,.26,.07,.09,.10,.05]); valid=ages<=.25
    print('age p95 s',np.quantile(ages,.95),'timely',int(valid.sum()),'of',len(ages))
    assert valid.sum()==9
    print('PASS')
if __name__=='__main__':main()
