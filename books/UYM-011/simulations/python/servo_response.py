"""Sentetik servo cevabı: analitik çözüm ve Euler karşılaştırması."""
import math
import csv
from pathlib import Path

J, b, tau = 0.02, 0.04, 0.1
dt, end = 0.001, 1.5

def exact(t):
    return tau / b * (1 - math.exp(-b*t/J))

def simulate():
    w = 0.0
    rows = []
    for k in range(round(end/dt)+1):
        t = k*dt
        rows.append((t, w, exact(t)))
        w += dt*(tau-b*w)/J
    return rows

def main():
    rows = simulate()
    err = max(abs(w-ref) for _,w,ref in rows)
    crossing = -J/b*math.log(1-b*2/tau)
    assert abs(exact(0.5)-1.580301397)<1e-8
    assert abs(crossing-0.804718956)<1e-8
    assert err<0.003
    assert exact(0.5)<2.0
    with Path(__file__).with_name("servo_response.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f)
        writer.writerow(("t_s","euler_rad_s","analytic_rad_s"))
        writer.writerows(rows)
    print(f"max_error={err:.6f}; target_time={crossing:.6f}")
    print("R-01: FAIL (expected baseline result)")

if __name__=="__main__":
    main()
