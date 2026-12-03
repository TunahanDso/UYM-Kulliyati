#!/usr/bin/env python3
"""Integer response-time analysis for an assumed task set."""
from dataclasses import dataclass
from pathlib import Path
import csv
from fractions import Fraction

@dataclass(frozen=True)
class Task:
    name: str
    period: int
    deadline: int
    cost: int
    block: int

BASE = (Task("Akim",50,50,12,2),
        Task("Dis",1000,1000,80,4),
        Task("Guvenlik",2000,2000,50,4),
        Task("Telemetri",10000,10000,500,4))

def utilization(tasks):
    return sum((Fraction(t.cost,t.period) for t in tasks),Fraction(0))

def response(task,higher):
    assert all(t.period>0 and 0<t.deadline<=t.period and
               t.cost>=0 and t.block>=0 for t in (task,*higher))
    r=task.cost+task.block
    while r<=task.deadline:
        nxt=task.cost+task.block+sum(
            ((r+t.period-1)//t.period)*t.cost for t in higher)
        if nxt==r:
            return r,True
        assert nxt>=r
        r=nxt
    return r,False

def main():
    r=[response(t,BASE[:i]) for i,t in enumerate(BASE)]
    assert r==[(14,True),(120,True),(182,True),(838,True)],r
    assert utilization(BASE)==Fraction(395,1000)
    stress=(Task("Akim",50,50,49,2),)+BASE[1:]
    assert utilization(stress)==Fraction(1135,1000)
    assert response(stress[0],())==(51,False)
    assert response(Task("short_deadline",1000,100,120,0),())==(120,False)
    assert 168_000_000*50//1_000_000==8400
    assert 8*20_000*2==320_000 and 32*8*2*2==1024
    assert Fraction(32,20_000)==Fraction(16,10_000)
    assert sum((18,16,4,12,8,10,20))==88 and 128-88==40
    assert 512-2*192-32-16==80
    out=Path(__file__).resolve().parents[1]/"data"
    out.mkdir(parents=True,exist_ok=True)
    with (out/"ch02_timing.csv").open("w",newline="",encoding="utf-8") as file:
        w=csv.writer(file)
        w.writerow(("task","baseline"))
        for i,t in enumerate(BASE):
            w.writerow((t.name,100*r[i][0]/t.deadline))
    print("ch02: budgets, deadline counterexamples and memory PASS",r)

if __name__=="__main__":
    main()
