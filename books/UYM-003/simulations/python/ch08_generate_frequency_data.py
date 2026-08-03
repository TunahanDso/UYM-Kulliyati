#!/usr/bin/env python3
"""Generate deterministic frequency-domain data for UYM-003 Chapter 8."""
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "data"
OUT.mkdir(parents=True, exist_ok=True)

w = np.logspace(-3, 3, 420)
a = 8.0 - 7.0 * w**2
b = 14.0 * w - w**3
base_mag2 = a**2 + b**2


def db(x: np.ndarray) -> np.ndarray:
    return 20.0 * np.log10(np.maximum(x, 1e-14))


def S(K: float) -> np.ndarray:
    return np.sqrt(base_mag2) / np.sqrt((a + K) ** 2 + b**2)


def T(K: float) -> np.ndarray:
    return K / np.sqrt((a + K) ** 2 + b**2)


W = 0.05 * (1.0 + w / 2.0) / (1.0 + w / 100.0)
columns = [w, db(S(30.0)), db(T(30.0)), db(S(10.0)), db(S(60.0)), -db(W)]
header = ["omega", "S_K30_dB", "T_K30_dB", "S_K10_dB", "S_K60_dB", "invW_dB"]
for K in (30.0, 90.0, 130.0):
    columns.extend([K * a / base_mag2, -K * b / base_mag2])
    header.extend([f"re_K{int(K)}", f"im_K{int(K)}"])

np.savetxt(
    OUT / "ch08_frequency_data.csv",
    np.column_stack(columns),
    delimiter=",",
    header=",".join(header),
    comments="",
)
