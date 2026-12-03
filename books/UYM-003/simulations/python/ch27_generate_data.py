#!/usr/bin/env python3
"""Educational SIL-like servo kernel with deterministic fault injection."""
import csv
import math
from dataclasses import dataclass
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]/"data"
T=.01
STEP_US=10000
FAULT_K=200
LIMIT=6.


@dataclass(frozen=True)
class Measurement:
    q: float
    v: float
    stamp_us: int
    seq: int


@dataclass
class Kernel:
    integ: float=0.
    last_seq: int=-1
    last_stamp: int=-(10**18)
    reason: str=""

    def step(self,now,measurement,exec_us):
        if self.reason:
            return 0.
        m=measurement
        if m is None:
            self.reason="MISSING"
        elif not math.isfinite(m.q) or not math.isfinite(m.v):
            self.reason="NONFINITE"
        elif m.stamp_us>now:
            self.reason="FUTURE"
        elif now-m.stamp_us>30000:
            self.reason="STALE"
        elif m.seq<=self.last_seq or m.stamp_us<=self.last_stamp:
            self.reason="SEQUENCE"
        elif abs(m.q)>3 or abs(m.v)>10:
            self.reason="RANGE"
        elif not 0<=exec_us<=5000:
            self.reason="DEADLINE"
        if self.reason:
            self.integ=0.
            return 0.
        self.last_seq=m.seq
        self.last_stamp=m.stamp_us
        uc=-46*m.q-7*m.v+self.integ
        ua=max(-LIMIT,min(LIMIT,uc))
        self.integ+=T*(64*(.5-m.q)+(ua-uc)/.2)
        return ua


def plant(q,v,u):
    eq=u/2
    a=2*(q-eq)+v
    b=-(q-eq)-v
    return eq+a*math.exp(-T)+b*math.exp(-2*T),-a*math.exp(-T)-2*b*math.exp(-2*T)


def simulate(scenario):
    q=v=0.
    kernel=Kernel()
    rows=[]
    first_fault=None
    for i in range(501):
        now=i*STEP_US
        m=Measurement(q,v,now,i)
        exec_us=2000
        if scenario=="boundary":
            # Consistently delayed timestamp stream, still monotonic.
            m=Measurement(q,v,now-30000,i)
            exec_us=5000
        if i==FAULT_K:
            if scenario=="missing":
                m=None
            elif scenario=="stale":
                m=Measurement(q,v,now-30001,i)
            elif scenario=="sequence":
                m=Measurement(q,v,now,i-1)
            elif scenario=="nonfinite":
                m=Measurement(float("nan"),v,now,i)
            elif scenario=="deadline":
                exec_us=5001
            elif scenario=="future":
                m=Measurement(q,v,now+1,i)
            elif scenario=="range":
                m=Measurement(3.001,v,now,i)
        u=kernel.step(now,m,exec_us)
        assert math.isfinite(u) and abs(u)<=LIMIT
        if kernel.reason:
            assert u==0 and kernel.integ==0
            if first_fault is None:
                first_fault=i
        rows.append((i*T,q,u,kernel.reason))
        if i<500:
            q,v=plant(q,v,u)
    return rows,first_fault,kernel.reason


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cases=[("nominal",""),("missing","MISSING"),("stale","STALE"),
           ("sequence","SEQUENCE"),("nonfinite","NONFINITE"),("deadline","DEADLINE"),
           ("future","FUTURE"),("range","RANGE"),("boundary","")]
    results={}
    summary=[]
    for scenario,expected in cases:
        rows,first,reason=simulate(scenario)
        assert reason==expected
        if expected:
            assert first==FAULT_K
            assert all(r[2]==0 and r[3]==expected for r in rows[FAULT_K:])
        else:
            assert first is None and abs(rows[-1][1]-.5)<.002
        assert rows==simulate(scenario)[0]
        results[scenario]=rows
        summary.append((scenario,expected or "RUN",reason or "RUN",
                        "" if first is None else first*T,
                        max(abs(r[2]) for r in rows),rows[-1][1],"PASS"))
    with (OUT/"ch27_sil.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(("time_s","q_nominal","u_nominal","q_fault","u_fault"))
        for a,b in zip(results["nominal"],results["missing"]):
            w.writerow((a[0],a[1],a[2],b[1],b[2]))
    with (OUT/"ch27_acceptance.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(("scenario","expected","actual","fault_time_s","peak_force","final_q","result"))
        w.writerows(summary)
    print("Chapter 27: 9 SIL cases, deterministic replay, force bounds and latch passed",summary)


if __name__=="__main__":
    main()
