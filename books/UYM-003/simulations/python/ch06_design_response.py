#!/usr/bin/env python3
"""Generate exact and dominant-second-order step responses for Chapter 6."""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

K = 6.557217721772177
DOMINANT = complex(-0.7193618075782449, 0.9592197556700851)
ZETA = -DOMINANT.real / abs(DOMINANT)
WN = abs(DOMINANT)
WD = WN * np.sqrt(1.0 - ZETA**2)


def exact_step(t: np.ndarray) -> np.ndarray:
    roots = np.roots([1.0, 6.0, 8.0, K])
    values = np.ones_like(t, dtype=complex)
    for p in roots:
        derivative = 3.0 * p**2 + 12.0 * p + 8.0
        residue = K / (p * derivative)
        values += residue * np.exp(p * t)
    return values.real


def second_order_step(t: np.ndarray) -> np.ndarray:
    factor = ZETA / np.sqrt(1.0 - ZETA**2)
    return 1.0 - np.exp(-ZETA * WN * t) * (
        np.cos(WD * t) + factor * np.sin(WD * t)
    )


def main() -> None:
    t = np.linspace(0.0, 12.0, 241)
    exact = exact_step(t)
    approx = second_order_step(t)
    output = Path(__file__).resolve().parents[1] / "data" / "ch06_design_response.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["time_s", "exact", "second_order"])
        writer.writerows(zip(t, exact, approx))
    print(f"Wrote {len(t)} rows to {output}")


if __name__ == "__main__":
    main()
