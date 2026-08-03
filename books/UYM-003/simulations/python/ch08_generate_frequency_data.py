#!/usr/bin/env python3
"""Generate deterministic frequency-domain data for UYM-003 Chapter 8.

Uses only the Python standard library so GitHub Actions does not require
third-party numerical packages.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
OUT.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = OUT / "ch08_frequency_data.csv"

POINT_COUNT = 420
GAINS = (30.0, 90.0, 130.0)


def db(value: float) -> float:
    """Return a numerically safe amplitude ratio in decibels."""
    return 20.0 * math.log10(max(value, 1.0e-14))


def sensitivity_magnitude(k_gain: float, a: float, b: float) -> float:
    numerator = math.hypot(a, b)
    denominator = math.hypot(a + k_gain, b)
    return numerator / denominator


def complementary_sensitivity_magnitude(k_gain: float, a: float, b: float) -> float:
    return k_gain / math.hypot(a + k_gain, b)


header = [
    "omega",
    "S_K30_dB",
    "T_K30_dB",
    "S_K10_dB",
    "S_K60_dB",
    "invW_dB",
]
for gain in GAINS:
    header.extend((f"re_K{int(gain)}", f"im_K{int(gain)}"))

with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as csv_file:
    writer = csv.writer(csv_file)
    writer.writerow(header)

    for index in range(POINT_COUNT):
        exponent = -3.0 + 6.0 * index / (POINT_COUNT - 1)
        omega = 10.0**exponent
        a_value = 8.0 - 7.0 * omega**2
        b_value = 14.0 * omega - omega**3
        base_magnitude_squared = a_value**2 + b_value**2

        uncertainty_weight = 0.05 * (1.0 + omega / 2.0) / (1.0 + omega / 100.0)

        row = [
            omega,
            db(sensitivity_magnitude(30.0, a_value, b_value)),
            db(complementary_sensitivity_magnitude(30.0, a_value, b_value)),
            db(sensitivity_magnitude(10.0, a_value, b_value)),
            db(sensitivity_magnitude(60.0, a_value, b_value)),
            -db(uncertainty_weight),
        ]

        for gain in GAINS:
            row.extend(
                (
                    gain * a_value / base_magnitude_squared,
                    -gain * b_value / base_magnitude_squared,
                )
            )

        writer.writerow(row)

print(f"Generated {OUTPUT_FILE} with {POINT_COUNT} rows.")
