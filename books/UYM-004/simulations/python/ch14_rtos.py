"""Integer-microsecond, single-core fixed-priority response-time model."""
from dataclasses import dataclass
from pathlib import Path
import csv

@dataclass(frozen=True)
class Task:
    name: str
    period: int
    cost: int
    deadline: int
    block: int = 0

def ceil_div(a: int, b: int) -> int:
    return (a + b - 1) // b

def response(task: Task, higher: list[Task]) -> tuple[int, bool]:
    assert 0 < task.cost <= task.period
    assert 0 < task.deadline <= task.period and task.block >= 0
    r = task.cost + task.block
    while True:
        q = task.cost + task.block + sum(
            ceil_div(r, h.period) * h.cost for h in higher
        )
        if q > task.deadline:
            return q, False
        if q == r:
            return q, True
        assert q > r
        r = q

def tasks(block: int = 3) -> list[Task]:
    return [
        Task("irq", 50, 4, 50),
        Task("current", 50, 9, 31, block),
        Task("outer", 1000, 70, 1000, 3),
        Task("comms", 10000, 250, 10000, 3),
        Task("log", 20000, 300, 20000),
    ]

def analyze(items: list[Task]) -> list[tuple[int, bool]]:
    return [response(t, items[:i]) for i, t in enumerate(items)]

def main() -> None:
    assert ceil_div(50, 50) == 1 and ceil_div(51, 50) == 2
    nominal = analyze(tasks())
    assert nominal == [(4, True), (16, True), (99, True),
                       (440, True), (841, True)]
    assert analyze(tasks(18))[1] == (31, True)
    assert analyze(tasks(19))[1] == (32, False)
    assert analyze(tasks(24))[1] == (37, False)
    out = Path(__file__).resolve().parents[2] / "data/ch14_block_sweep.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["blocking_us", "analysis_us", "deadline_pass"])
        for b in range(31):
            r, ok = analyze(tasks(b))[1]
            assert r == 13 + b and ok == (b <= 18)
            writer.writerow([b, r, int(ok)])
    print("UYM-004 ch14 PASS: nominal + boundary + 31 blocking cases")

if __name__ == "__main__":
    main()
