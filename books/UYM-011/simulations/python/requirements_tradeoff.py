"""Synthetic requirements trade-off; Python standard library."""
import math
import csv
from pathlib import Path

def torque_required(J, b, target, deadline):
    if min(J,b,target,deadline) <= 0:
        raise ValueError("Positive parameters required")
    return b*target/(-math.expm1(-b*deadline/J))

def evaluate():
    nominal=torque_required(.02,.04,2,.5)
    robust=torque_required(.022,.044,2,.5)
    jmax=-.04*.5/math.log1p(-.04*2/.1)
    current=(robust+.025)/.08
    age=sum([10,12,5,8,3])
    assert abs(nominal-.1265581365)<1e-9
    assert abs(robust-.1392139502)<1e-9
    assert abs(jmax-.0124266987)<1e-9
    assert age==38 and 50-age==12
    assert all(torque_required(J,b,2,.5)<=robust+1e-12
               for J in [.018,.020,.022] for b in [.036,.04,.044])
    return nominal,robust,jmax,current,age

if __name__=="__main__":
    print(evaluate())
    with Path(__file__).with_name("requirements_tradeoff.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(["J_kg_m2","b_Nm_s_rad","tau_min_Nm"])
        for n in range(21):
            for b in [.036,.04,.044]:
                J=.01+n*.001
                w.writerow([J,b,torque_required(J,b,2,.5)])
