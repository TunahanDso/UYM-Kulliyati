"""Offline EtherCAT teaching model: no NIC access, no live controller."""
from itertools import product
from math import isclose
import struct


def encode(datagrams):
    body = bytearray()
    if not datagrams:
        raise ValueError('empty frame')
    for i, (cmd, idx, address, data, wkc) in enumerate(datagrams):
        if cmd not in (10, 11, 12) or not 0 <= len(data) <= 1486:
            raise ValueError('logical datagram')
        flags = len(data) | (0x8000 if i+1 < len(datagrams) else 0)
        body += struct.pack('<BBIHH', cmd, idx, address, flags, 0)
        body += data + struct.pack('<H', wkc)
    if len(body) > 1498:
        raise ValueError('Ethernet payload limit')
    return struct.pack('<H', 0x1000 | len(body)) + body


def decode(raw):
    if len(raw) < 2 or len(raw) > 1500:
        raise ValueError('frame size')
    header, = struct.unpack_from('<H', raw)
    end = 2 + (header & 0x7ff)
    if header >> 11 != 2 or not 14 <= end <= len(raw):
        raise ValueError('header')
    pos = 2
    out = []
    while pos < end:
        if end-pos < 12:
            raise ValueError('truncated header')
        cmd, idx, address, flags, irq = struct.unpack_from('<BBIHH', raw, pos)
        n = flags & 0x7ff
        nxt = pos+12+n
        if cmd not in (10,11,12) or flags & 0x7800 or irq or nxt > end:
            raise ValueError('unsupported fields or length')
        if bool(flags & 0x8000) != (nxt < end):
            raise ValueError('chain flag')
        out.append((cmd,idx,address,bytes(raw[pos+10:pos+10+n]),struct.unpack_from('<H',raw,pos+10+n)[0]))
        pos = nxt
    return out


def lrw_wkc(accesses):
    return sum(int(read)+2*int(write) for read,write in accesses) & 0xffff


def occupied(data_lengths, rate=100e6):
    payload = 2+sum(12+n for n in data_lengths)
    if not data_lengths or any(n<0 for n in data_lengths) or payload>1500 or rate<=0:
        raise ValueError('frame budget')
    return 8*(38+max(46,payload))/rate


def phase_margin(period, sample, tx, transport, setup, uncertainty):
    return period+sample-tx-transport-setup-uncertainty


def main():
    cases=0
    for n in range(1487):
        d=[(12,7,0x10000,bytes([n%256])*n,12)]
        raw=encode(d)
        assert decode(raw)==d
        assert len(raw)==n+14
        cases+=1
    for n,m in product(range(0,101,5),repeat=2):
        d=[(10,1,0x10000,bytes(n),4),(11,2,0x20000,bytes(m),4)]
        assert decode(encode(d))==d
    raw=encode([(12,7,0x10000,bytes(16),12)])
    for cut in range(len(raw)):
        try: decode(raw[:cut])
        except ValueError: pass
        else: raise AssertionError('truncated data accepted')
    for access in product(((False,False),(True,False),(False,True),(True,True)),repeat=4):
        assert lrw_wkc(access)==sum((0,1,2,3)[int(r)+2*int(w)] for r,w in access)
    assert lrw_wkc([(True,True)]*4)==12
    assert lrw_wkc([(True,True)]*3+[(True,False)])==10
    assert isclose(occupied([256]),24.64e-6)
    assert isclose(occupied([128,128]),25.6e-6)
    assert phase_margin(250,0,140,40,20,2)==48
    assert phase_margin(250,0,200,40,20,2)==-12
    print(f'single datagrams={cases}; paired datagrams=441; truncations={len(raw)}; WKC scenarios=256')
    print('LRW/LRD+LWR occupancy us:',occupied([256])*1e6,occupied([128,128])*1e6)
    print('phase margins us: 48, -12')

if __name__=='__main__':
    main()
