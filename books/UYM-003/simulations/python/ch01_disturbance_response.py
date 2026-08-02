"""UYM-003 Bölüm 1: açık ve kapalı çevrim bozucu cevabı.

Model:
    m dv/dt + b v = u + F_d
Açık çevrim:
    u = 0
Kapalı çevrim:
    u = -K_v v

Çıktı dosyası, PGFPlots tarafından doğrudan kullanılır.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

MASS_KG = 20.0
VISCOUS_FRICTION_NS_PER_M = 80.0
VELOCITY_FEEDBACK_NS_PER_M = 320.0
DISTURBANCE_N = 40.0
DURATION_S = 1.5
STEP_S = 0.01


def first_order_step(final_value: float, rate: float, time_s: float) -> float:
    """Return x(t)=x_inf(1-exp(-rate*t)) for t >= 0."""
    return final_value * (1.0 - math.exp(-rate * time_s))


def main() -> None:
    output = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "ch01_disturbance_response.csv"
    )
    output.parent.mkdir(parents=True, exist_ok=True)

    open_final = DISTURBANCE_N / VISCOUS_FRICTION_NS_PER_M
    closed_final = DISTURBANCE_N / (
        VISCOUS_FRICTION_NS_PER_M + VELOCITY_FEEDBACK_NS_PER_M
    )
    open_rate = VISCOUS_FRICTION_NS_PER_M / MASS_KG
    closed_rate = (
        VISCOUS_FRICTION_NS_PER_M + VELOCITY_FEEDBACK_NS_PER_M
    ) / MASS_KG

    sample_count = int(round(DURATION_S / STEP_S)) + 1
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["time_s", "open_loop_mps", "closed_loop_mps"])
        for index in range(sample_count):
            time_s = index * STEP_S
            writer.writerow(
                [
                    f"{time_s:.4f}",
                    f"{first_order_step(open_final, open_rate, time_s):.8f}",
                    f"{first_order_step(closed_final, closed_rate, time_s):.8f}",
                ]
            )

    print(f"Wrote {output}")
    print(f"Open-loop steady deviation: {open_final:.3f} m/s")
    print(f"Closed-loop steady deviation: {closed_final:.3f} m/s")


if __name__ == "__main__":
    main()
