"""Generate reproducible P/PI/PID step responses for UYM-003 Chapter 5.

Plant: G(s) = 1 / (s + 1), unity feedback.
Controllers:
  P   : Kp = 2
  PI  : Kp = 2, Ki = 3
  PID : Kp = 3, Ki = 4, Kd = 0.2 (ideal form for this comparison)
"""
from pathlib import Path
import csv
import numpy as np
from scipy import signal


def step(num: list[float], den: list[float], t: np.ndarray) -> np.ndarray:
    system = signal.TransferFunction(num, den)
    _, y = signal.step(system, T=t)
    return y


def main() -> None:
    t = np.linspace(0.0, 6.0, 601)

    # Closed-loop transfer functions with unity feedback.
    y_p = step([2.0], [1.0, 3.0], t)
    y_pi = step([2.0, 3.0], [1.0, 3.0, 3.0], t)
    y_pid = step([0.2, 3.0, 4.0], [1.2, 4.0, 4.0], t)

    out = Path(__file__).resolve().parents[1] / "data" / "ch05_pid_comparison.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["time_s", "p", "pi", "pid"])
        for row in zip(t, y_p, y_pi, y_pid):
            writer.writerow([f"{value:.6f}" for value in row])

    print(out)


if __name__ == "__main__":
    main()
