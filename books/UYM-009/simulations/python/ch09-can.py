"""Classical base-format CAN teaching model, not a bus driver."""
from itertools import product
from random import Random
import csv
import sys


def bits(value, width):
    if not 0 <= value < (1 << width):
        raise ValueError('field out of range')
    return [(value >> i) & 1 for i in range(width-1, -1, -1)]


def crc15(seq):
    reg = 0
    for bit in seq:
        feedback = ((reg >> 14) & 1) ^ bit
        reg = (reg << 1) & 0x7fff
        if feedback:
            reg ^= 0x4599
    return reg


def stuff(seq):
    out = []
    last = None
    run = 0
    for bit in seq:
        out.append(bit)
        run = run + 1 if bit == last else 1
        last = bit
        if run == 5:
            last = 1-bit
            out.append(last)
            run = 1
    return out


def destuff(seq):
    out = []
    last = None
    run = 0
    for bit in seq:
        if run == 5:
            if bit == last:
                raise ValueError('stuff error')
            last, run = bit, 1
            continue
        out.append(bit)
        run = run + 1 if bit == last else 1
        last = bit
    if run == 5:
        raise ValueError('missing stuff bit')
    return out


def frame(identifier, payload):
    if len(payload) > 8:
        raise ValueError('classical data length')
    prefix = [0] + bits(identifier,11) + [0,0,0] + bits(len(payload),4)
    for byte in payload:
        prefix += bits(byte,8)
    core = prefix + bits(crc15(prefix),15)
    # CRC delimiter, ACK slot observed dominant, ACK delimiter, EOF, intermission
    return stuff(core) + [1,0,1] + [1]*10


def arbitrate(ids):
    active = list(range(len(ids)))
    words = [bits(x,11) for x in ids]
    for k in range(11):
        bus = min(words[i][k] for i in active)
        active = [i for i in active if words[i][k] == bus]
    return active


def upper_bits(n):
    if not 0 <= n <= 8:
        raise ValueError('length')
    return 47+8*n+(33+8*n)//4


def schedule(jobs):
    """(release_bit, identifier, duration_bits) jobs, unique job index."""
    pending = list(enumerate(jobs))
    now = 0
    result = []
    while pending:
        now = max(now, min(j[1][0] for j in pending))
        idx,(release,identifier,duration) = min(
            (j for j in pending if j[1][0] <= now), key=lambda j:(j[1][1],j[0]))
        pending.remove((idx,(release,identifier,duration)))
        result.append((idx,now,now+duration,now+duration-release))
        now += duration
    return result


def main():
    assert crc15(bits(0x313233343536373839,72)) == 0x059e
    pairs = 0
    for a,b in product(range(2048), (0,1,0x123,0x7ff)):
        expected = [i for i,x in enumerate((a,b)) if x==min(a,b)]
        assert arbitrate([a,b]) == expected
        pairs += 1
    runs = 0
    for n in range(13):
        for x in range(1<<n):
            raw = bits(x,n)
            encoded = stuff(raw)
            assert destuff(encoded) == raw
            assert all(len(set(encoded[i:i+6]))>1 for i in range(len(encoded)-5))
            runs += 1
    rng = Random(9009)
    frames = 0
    for n in range(9):
        for _ in range(300):
            wire=frame(rng.randrange(2048),bytes(rng.randrange(256) for _ in range(n)))
            assert 47+8*n <= len(wire) <= upper_bits(n)
            assert crc15(destuff(wire[:-13])) == 0
            frames += 1
    assert upper_bits(8)==135
    assert schedule([(0,0x300,135),(1,0x080,135),(1,0x100,135)]) == [(0,0,135,135),(1,135,270,269),(2,270,405,404)]
    jobs=[(k*1000,0x100,135) for k in range(20)]+[(k*2000,0x080,135) for k in range(10)]+[(k*5000,0x300,135) for k in range(4)]
    trace=schedule(jobs)
    assert len(trace)==34
    assert all(trace[i][2]<=trace[i+1][1] for i in range(len(trace)-1))
    assert max(row[3] for row in trace)==405
    print(f'arbitration pairs={pairs}; stuffing words={runs}; frames={frames}; jobs={len(trace)}; max_response_bits={max(row[3] for row in trace)}')
    w=csv.writer(sys.stdout)
    w.writerow(['job','start_bit','end_bit','response_bits'])
    w.writerows(trace)

if __name__=='__main__':
    main()
