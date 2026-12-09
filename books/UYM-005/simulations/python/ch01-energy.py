"""UYM-005 ch01: DC machine energy audit; standard library only.
Run: python simulations/python/ch01-energy.py
All values are illustrative, not hardware measurements.
"""
import csv
import math
from pathlib import Path

L, J, KE, KT, B = 0.002, 0.02, 0.1, 0.1, 0.002
V = 14.8
END = 2.0


def load(t):
    return min(1.0, max(0.0, (t - 0.25) / 0.1))


def rates(t, x, resistance, wrong):
    i, w = x[:2]
    emf = KE * w * (-1 if wrong else 1)
    return ((V - resistance * i - emf) / L,
            (KT * i - B * w - load(t)) / J,
            V * i, resistance * i * i, B * w * w,
            load(t) * w, abs(V * i))


def step(t, x, dt, resistance, wrong):
    def add(a, b, h):
        return tuple(u + h * v for u, v in zip(a, b))
    k1 = rates(t, x, resistance, wrong)
    k2 = rates(t + dt / 2, add(x, k1, dt / 2), resistance, wrong)
    k3 = rates(t + dt / 2, add(x, k2, dt / 2), resistance, wrong)
    k4 = rates(t + dt, add(x, k3, dt), resistance, wrong)
    return tuple(a + dt * (b + 2*c + 2*d + e) / 6
                 for a, b, c, d, e in zip(x, k1, k2, k3, k4))


def run(dt, resistance=0.4, wrong=False):
    n = round(END / dt)
    assert math.isclose(n * dt, END)
    x = (0.0,) * 7
    rows = []
    for j in range(n + 1):
        t = j * dt
        i, w, ein, ecu, efr, eload, eabs = x
        stored = (L*i*i + J*w*w) / 2
        residual = ein - ecu - efr - eload - stored
        normalized = abs(residual) / max(1.0, eabs)
        rows.append((t, i, w, V*i, resistance*i*i, B*w*w,
                     load(t)*w, stored, ein, ecu, efr, eload,
                     residual, normalized))
        if j != n:
            x = step(t, x, dt, resistance, wrong)
    return rows


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("t_s", "i_A", "omega_rad_s", "p_in_W",
                         "p_cu_W", "p_friction_W", "p_load_W",
                         "stored_J", "input_J", "copper_J",
                         "friction_J", "load_J", "residual_J",
                         "relative_residual"))
        writer.writerows(rows)


def main():
    root = Path(__file__).resolve().parents[1] / "data"
    coarse = run(0.0005)
    fine = run(0.00025)
    wrong = run(0.0005, wrong=True)
    hot = run(0.0005, resistance=0.5)
    for name, data in (("nominal", coarse), ("fine", fine),
                       ("wrong-emf", wrong), ("hot", hot)):
        write_csv(root / ("ch01-" + name + ".csv"), data)
        print(name, "final i,w:", data[-1][1:3],
              "max relative residual:", max(r[-1] for r in data))
    # Educational numerical acceptance, not product tolerances.
    e1 = max(r[-1] for r in coarse)
    e2 = max(r[-1] for r in fine)
    assert e1 < 1e-3 and e2 < e1
    assert abs(coarse[-1][1] - fine[-1][1]) < 0.01
    assert abs(coarse[-1][2] - fine[-1][2]) < 0.01
    assert max(r[-1] for r in wrong) > 0.1
    assert hot[-1][2] < coarse[-1][2]
    print("PASS: numerical energy, refinement, sign fault and resistance checks")


if __name__ == "__main__":
    main()
