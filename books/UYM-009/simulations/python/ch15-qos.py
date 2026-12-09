"""UYM-009 ch15: offline VLAN, multicast and egress scheduling models."""
from itertools import product
from ipaddress import IPv4Address
from math import isclose


def tci(pcp, dei, vid):
    if not (0 <= pcp <= 7 and dei in (0, 1) and 0 <= vid <= 4094):
        raise ValueError('TCI fields')
    return (pcp << 13) | (dei << 12) | vid


def decode_tci(value):
    if not 0 <= value <= 65535 or value & 4095 == 4095:
        raise ValueError('TCI')
    return value >> 13, (value >> 12) & 1, value & 4095


def multicast_mac(ip):
    addr = IPv4Address(ip)
    if not addr.is_multicast:
        raise ValueError('not IPv4 multicast')
    return bytes.fromhex('01005e') + (int(addr) & 0x7fffff).to_bytes(3, 'big')


def schedule(jobs, priority=True):
    # (release_us, class, occupancy_us); larger class is higher priority.
    pending = list(enumerate(jobs))
    now = 0
    result = []
    while pending:
        now = max(now, min(job[0] for _, job in pending))
        ready = [(i, j) for i, j in pending if j[0] <= now]
        i, j = min(ready, key=lambda x: (-x[1][1] if priority else 0, x[1][0], x[0]))
        pending.remove((i, j))
        start = now
        now += j[2]
        result.append((i, start, now, start-j[0]))
    return result


def leftover(capacity, high_rate, high_burst, blocking_bits):
    if not 0 <= high_rate < capacity or min(high_burst, blocking_bits) < 0:
        raise ValueError('service parameters')
    rate = capacity-high_rate
    return rate, (high_burst+blocking_bits)/rate


def main():
    cases = 0
    for p,d,v in product(range(8),range(2),range(4095)):
        assert decode_tci(tci(p,d,v)) == (p,d,v)
        cases += 1
    assert tci(5,0,20) == 0xa014
    for p,d in product(range(8),range(2)):
        try: decode_tci((p<<13)|(d<<12)|4095)
        except ValueError: pass
        else: raise AssertionError('reserved VID accepted')
    for low in (0,1,0x10203,0x7fffff):
        aliases = [IPv4Address(0xe0000000 | (hi<<23) | low) for hi in range(32)]
        assert len(set(aliases)) == 32
        assert len(set(map(multicast_mac,aliases))) == 1
    assert multicast_mac('239.1.2.3').hex() == '01005e010203'
    jobs = [(0,0,123.36),(1,0,123.36),(2,7,7.04),(3,7,7.04)]
    sp = schedule(jobs)
    fifo = schedule(jobs,False)
    assert [x[0] for x in sp] == [0,2,3,1]
    assert [x[0] for x in fifo] == [0,1,2,3]
    assert isclose(sp[1][3],121.36)
    assert isclose(fifo[2][3],244.72)
    rate,latency=leftover(100e6,20e6,8000,12336)
    assert rate==80e6 and isclose(latency,254.2e-6)
    assert isclose(latency+16000/rate,454.2e-6)
    print(f'TCI round trips={cases}; reserved VID rejections=16; multicast alias sets=4')
    print(f'High priority wait SP/FIFO (us): {sp[1][3]:.2f}/{fifo[2][3]:.2f}')
    print(f'Leftover rate={rate/1e6:.1f} Mbit/s, latency={latency*1e6:.1f} us')

if __name__=='__main__':
    main()
