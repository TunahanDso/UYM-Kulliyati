#!/usr/bin/env python3
"""Generate root-locus data for L(s)=K/[s(s+2)(s+4)]."""
from __future__ import annotations

import csv
import itertools
from pathlib import Path

import numpy as np


def track_roots(gains: np.ndarray) -> list[tuple[complex, complex, complex]]:
    tracked: list[tuple[complex, complex, complex]] = []
    previous = np.array([-4.0 + 0j, -2.0 + 0j, 0.0 + 0j])

    for gain in gains:
        roots = np.roots([1.0, 6.0, 8.0, float(gain)])
        candidates = list(itertools.permutations(roots))
        chosen = min(candidates, key=lambda p: sum(abs(p[i] - previous[i]) for i in range(3)))
        ordered = np.array(chosen, dtype=complex)
        tracked.append(tuple(ordered))
        previous = ordered
    return tracked


def main() -> None:
    gains = np.concatenate([
        np.linspace(0.0, 12.0, 121),
        np.linspace(12.5, 60.0, 96),
    ])
    roots = track_roots(gains)

    output = Path(__file__).resolve().parents[1] / "data" / "ch06_root_locus.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow([
            "K",
            "b1_re", "b1_im",
            "b2_re", "b2_im",
            "b3_re", "b3_im",
        ])
        for gain, branch in zip(gains, roots):
            row = [gain]
            for root in branch:
                row.extend([root.real, root.imag])
            writer.writerow(row)

    print(f"Wrote {len(gains)} rows to {output}")


if __name__ == "__main__":
    main()
