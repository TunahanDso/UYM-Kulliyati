"""Single-mutex, three-job ideal fixed-priority trace."""
from pathlib import Path
import csv

def run(middle_cost: int, inherit: bool) -> tuple[int, str]:
    assert 0 <= middle_cost <= 30
    left = {"L": 8, "M": middle_cost, "H": 2}
    trace = []
    h_finish = None
    # L owns the mutex initially; H needs it from release at t=1.
    for t in range(sum(left.values())):
        blocked = t >= 1 and left["H"] > 0 and left["L"] > 0
        ready = {}
        if left["L"]:
            ready["L"] = 3 if blocked and inherit else 1
        if t >= 2 and left["M"]:
            ready["M"] = 2
        if t >= 1 and left["H"] and not blocked:
            ready["H"] = 3
        job = max(ready, key=ready.__getitem__)
        left[job] -= 1
        trace.append(job)
        if job == "H" and left["H"] == 0:
            h_finish = t + 1
    assert h_finish is not None and not any(left.values())
    return h_finish - 1, "".join(trace)

def main() -> None:
    assert run(12, False) == (21, "LL" + "M" * 12 + "L" * 6 + "HH")
    assert run(12, True) == (9, "L" * 8 + "HH" + "M" * 12)
    out = Path(__file__).resolve().parents[2] / "data/ch15_inversion.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["middle_us", "no_inheritance_us", "inheritance_us"])
        for m in range(31):
            r0, _ = run(m, False)
            r1, _ = run(m, True)
            assert (r0, r1) == (9 + m, 9)
            w.writerow([m, r0, r1])
    print("ch15 priority inversion PASS: 62 scenarios")

if __name__ == "__main__":
    main()
