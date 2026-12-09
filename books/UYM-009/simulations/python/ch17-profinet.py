"""Offline PROFINET timing and fixed-layout teaching models; no network I/O."""
from itertools import product
from math import isclose
import struct


def update_us(send_clock, reduction):
    if not 1 <= send_clock <= 65535 or not 1 <= reduction <= 65535:
        raise ValueError('timing factors')
    return 31.25 * send_clock * reduction


def encode_cyclic(frame_id, io, cycle, data_status, transfer_status):
    # Configured C_SDU already contains the applicable IOXS and padding.
    if not 0 <= frame_id <= 65535 or not 40 <= len(io) <= 1494:
        raise ValueError('configured layout')
    return struct.pack('>H', frame_id)+io+struct.pack('>HBB',cycle,data_status,transfer_status)


def decode_cyclic(raw, frame_id, io_size):
    if not 40 <= io_size <= 1494 or len(raw) != io_size+6:
        raise ValueError('configured size')
    if struct.unpack_from('>H',raw)[0] != frame_id:
        raise ValueError('frame id')
    return raw[2:-4],struct.unpack('>HBB',raw[-4:])


def counter_delta(current, previous):
    return (current-previous)&0xffff


def occupancy(c_sdu, rate=100e6):
    if not 40 <= c_sdu <= 1494 or rate <= 0:
        raise ValueError('port budget')
    return 8*(c_sdu+6+38)/rate*1e6


def schedule_ok(slots, period):
    # slots = (port, start_us, duration_us); independent egress ports.
    if period <= 0: return False
    ports={}
    for port,start,duration in slots:
        if start < 0 or duration <= 0 or start+duration > period: return False
        ports.setdefault(port,[]).append((start,start+duration))
    return all(all(a[1] <= b[0] for a,b in zip(s,s[1:])) for s in map(sorted,ports.values()))


def main():
    n=0
    for size in range(40,1495):
        io=bytes([size%256])*size
        raw=encode_cyclic(0x8000,io,65504,0x35,0)
        assert decode_cyclic(raw,0x8000,size)==(io,(65504,0x35,0))
        n+=1
    sample=encode_cyclic(0x8000,bytes(40),32,0x35,0)
    for i in range(len(sample)):
        try: decode_cyclic(sample[:i],0x8000,40)
        except ValueError: pass
        else: raise AssertionError('truncation accepted')
    for sc,rr in product((1,2,4,8,16,32,64,128),repeat=2):
        assert isclose(update_us(sc,rr),31.25*sc*rr)
    for old,step in product(range(0,65536,257),(1,8,32,128)):
        assert counter_delta((old+step)&65535,old)==step
    assert update_us(8,4)==1000
    assert counter_delta(0,65504)==32
    assert isclose(occupancy(40),6.72)
    assert isclose(occupancy(64),8.64)
    slots=[('p1',i*10,8.64) for i in range(4)]
    assert schedule_ok(slots,50)
    assert not schedule_ok(slots+[('p1',5,8.64)],50)
    assert schedule_ok(slots+[('p2',5,8.64)],50)
    assert not schedule_ok([('p1',45,8.64)],50)
    print(f'configured layouts={n}; truncations={len(sample)}; timing pairs=64; wrap cases=1024')
    print('64-byte C_SDU occupancy us:',occupancy(64),'four slots:',4*occupancy(64))
    print('schedule tests=4; 1 ms factor pair=8*4')

if __name__=='__main__':
    main()
