#!/usr/bin/env python3
"""Generate deterministic state-space data for UYM-003 Chapter 11."""
from __future__ import annotations
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
OUT.mkdir(parents=True, exist_ok=True)


def rk4_step(state, dt, deriv):
    k1 = deriv(state)
    s2 = [x + 0.5*dt*k for x, k in zip(state, k1)]
    k2 = deriv(s2)
    s3 = [x + 0.5*dt*k for x, k in zip(state, k2)]
    k3 = deriv(s3)
    s4 = [x + dt*k for x, k in zip(state, k3)]
    k4 = deriv(s4)
    return [x + dt*(a + 2*b + 2*c + d)/6 for x,a,b,c,d in zip(state,k1,k2,k3,k4)]

# Generic damped oscillator for phase portrait
phase_path = OUT / "ch11_phase_trajectory.csv"
state = [1.0, 0.0]
dt = 0.002
rows = []
def phase_deriv(s):
    q, v = s
    return [v, -4.0*q - 0.9*v]
for k in range(int(10/dt)+1):
    t = k*dt
    if k % 5 == 0:
        rows.append((t, state[0], state[1]))
    state = rk4_step(state, dt, phase_deriv)
with phase_path.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["time_s","position","velocity"]); w.writerows(rows)

# Electromechanical servo state model
m,b,k_s,Kt,Ke,R,L = 2.0,8.0,40.0,5.0,2.0,2.0,0.15
u = 10.0
def servo_deriv(s):
    x,v,i = s
    return [v, (-k_s*x-b*v+Kt*i)/m, (u-R*i-Ke*v)/L]
servo_path = OUT / "ch11_servo_step.csv"
state = [0.0,0.0,0.0]
dt = 0.0005
rows=[]
for n in range(int(3.0/dt)+1):
    t=n*dt
    if n % 10 == 0:
        rows.append((t,*state))
    state = rk4_step(state,dt,servo_deriv)
with servo_path.open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["time_s","position_m","velocity_mps","current_A"]); w.writerows(rows)
print(phase_path)
print(servo_path)
