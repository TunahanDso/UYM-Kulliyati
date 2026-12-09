"""UYM-012 ch10: timing and abstract update invariants, not a bootloader."""
from dataclasses import dataclass, replace
import math

TASKS = [(1, 1, .22, .04), (2, 2, .30, .04),
         (5, 5, .65, .04), (10, 10, .80, 0)]

def response_times(tasks):
    out = []
    for i, (period, deadline, cost, block) in enumerate(tasks):
        if min(period, deadline, cost) <= 0 or block < 0:
            raise ValueError("invalid task")
        r = cost + block
        for _ in range(1000):
            if r > deadline:
                break
            next_r = cost + block + sum(math.ceil(r / t) * c
                                         for t, _, c, _ in tasks[:i])
            if math.isclose(next_r, r, abs_tol=1e-12):
                r = next_r
                break
            r = next_r
        else:
            raise RuntimeError("iteration did not terminate")
        out.append((r, r <= deadline))
    return out

@dataclass(frozen=True)
class State:
    confirmed: str = "A"
    candidate: str | None = None
    complete: bool = False
    authorized: bool = False
    trial: bool = False

def start(s):
    assert s.candidate is None
    return replace(s, candidate="B" if s.confirmed == "A" else "A")

def write_complete(s):
    assert s.candidate is not None
    return replace(s, complete=True)

def verify(s, signature_ok, compatible):
    assert s.complete
    return replace(s, authorized=signature_ok and compatible)

def boot_trial(s):
    assert s.complete and s.authorized and s.candidate is not None
    return replace(s, trial=True)

def running(s):
    return s.candidate if s.trial and s.authorized else s.confirmed

def reset(s):
    # Conservative abstract recovery: discard any unconfirmed candidate.
    return State(confirmed=s.confirmed)

def confirm(s, healthy):
    assert s.trial and s.authorized
    return State(confirmed=s.candidate) if healthy else reset(s)

def test_updates():
    initial = State()
    count = 0
    for sig in (False, True):
        for compatible in (False, True):
            states = [initial, start(initial)]
            states.append(write_complete(states[-1]))
            states.append(verify(states[-1], sig, compatible))
            if sig and compatible:
                states.append(boot_trial(states[-1]))
                assert running(states[-1]) == "B"
                assert running(confirm(states[-1], False)) == "A"
                confirmed = confirm(states[-1], True)
                assert running(reset(confirmed)) == "B"
                count += 2
            else:
                try:
                    boot_trial(states[-1])
                except AssertionError:
                    count += 1
                else:
                    raise AssertionError("invalid candidate booted")
            for s in states:
                assert running(reset(s)) == "A"
                count += 1
    return count

if __name__ == "__main__":
    u = sum(c/t for t, _, c, _ in TASKS)
    assert math.isclose(u, .58)
    r = response_times(TASKS)
    assert all(ok for _, ok in r)
    assert all(math.isclose(x[0], y) for x, y in zip(r, [.26, .56, 1.43, 2.71]))
    assert sum([128,768,768,128,256]) == 2048
    assert 768-16-680 == 72
    assert 256-sum([56,48,40,24,32]) == 56
    days = 10000*8*32/1440
    seconds = 680*1024*8/100000+12
    fleet = 1-.999**1000
    print("CPU",u,"response ms",r)
    print("flash days",days,"update seconds",seconds,"fleet",fleet)
    print("abstract update checks",test_updates())
    print("All assertions passed.")
