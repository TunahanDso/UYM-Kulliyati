"""Synthetic timing budget and delayed integrator counterexample."""
from pathlib import Path
from fractions import Fraction
import csv
import math

ROOT = Path(__file__).resolve().parents[2] / "data"

def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    assert 34**3 * 2 == 78608
    assert 6 * 168 == 1008 and 870 + 160 == 1030
    passed = 0
    with (ROOT / "ch16_budget.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["ready_delay_us", "interference_us", "start_us",
                    "finish_us", "margin_us", "pass"])
        for d in range(16):
            for i in range(16):
                start = 27 + d + i
                finish = start + 6
                margin = min(42 - start, 48 - finish)
                ok = start <= 42 and finish <= 48
                assert ok == (d + i <= 15) and margin == 15 - d - i
                passed += int(ok)
                w.writerow([d, i, start, finish, margin, int(ok)])
    assert passed == 136
    k_gain = Fraction(6, 5)
    x = Fraction(1)
    previous = delayed = Fraction(1)
    with (ROOT / "ch16_control.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["k", "instant", "delayed"])
        for k in range(31):
            assert x == (-Fraction(1, 5))**k
            # Fixed decimal representation; exact rational recurrence.
            w.writerow([k, f"{float(x):.9f}", f"{float(delayed):.9f}"])
            x *= 1 - k_gain
            previous, delayed = delayed, delayed - k_gain * previous
    assert math.sqrt(float(k_gain)) > 1
    assert abs(float(x)) < 1e-15
    assert abs(float(delayed)) > 1
    print("ch16 PASS: 256 budgets (136 feasible), 31 control samples")

if __name__ == "__main__":
    main()
