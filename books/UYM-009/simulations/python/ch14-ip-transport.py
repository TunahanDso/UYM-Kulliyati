"""UYM-009 ch14: offline IP/UDP and application freshness models."""
import ipaddress
import struct
from math import isclose
from itertools import product


def checksum(data):
    if len(data) % 2:
        data += b'\0'
    total = sum((data[i] << 8) | data[i+1] for i in range(0, len(data), 2))
    while total >> 16:
        total = (total & 65535) + (total >> 16)
    return (~total) & 65535


def pseudo(src, dst, length):
    a,b = ipaddress.ip_address(src),ipaddress.ip_address(dst)
    if a.version != b.version or not 8 <= length <= 65535:
        raise ValueError('address family or length')
    if a.version == 4:
        return a.packed+b.packed+struct.pack('>BBH',0,17,length)
    return a.packed+b.packed+struct.pack('>I3xB',length,17)


def udp(src, dst, sport, dport, payload):
    length = 8+len(payload)
    p = pseudo(src,dst,length)
    raw = struct.pack('>HHHH',sport,dport,length,0)+payload
    c = checksum(p+raw) or 65535
    return raw[:6]+struct.pack('>H',c)+raw[8:]


def valid_udp(src,dst,raw):
    if not 8 <= len(raw) <= 65535:
        return False
    _,_,length,c = struct.unpack('>HHHH',raw[:8])
    return length==len(raw) and c!=0 and checksum(pseudo(src,dst,length)+raw)==0


def fragment_sizes(payload, mtu, header=20):
    # IPv4, fixed header, no options; returns (offset in 8-byte units, size, MF).
    if not 0 < payload <= 65535-header or not 20 <= header <= 60 or header%4 or mtu<header+8:
        raise ValueError('fragment budget')
    chunk=(mtu-header)//8*8
    out=[]; offset=0
    while payload-offset > mtu-header:
        out.append((offset//8,chunk,True)); offset+=chunk
    out.append((offset//8,payload-offset,False))
    return out


def newer(a,b):
    return 0 < ((a-b)&0xffffffff) < 0x80000000


def fresh(seq,last,produced,now,max_age,uncertainty):
    # Shared time domain; reject impossible future ages and ambiguous sequence.
    age=now-produced
    return newer(seq,last) and age>=-uncertainty and age+uncertainty<=max_age


def main():
    assert checksum(bytes.fromhex('0001f203f4f5f6f7'))==0x220d
    count=0
    for src,dst in [('192.0.2.1','192.0.2.2'),('2001:db8::1','2001:db8::2')]:
        for n in range(1473):
            raw=udp(src,dst,5055,5060,bytes([n%256])*n)
            assert valid_udp(src,dst,raw)
            count+=1
        raw=udp(src,dst,5055,5060,b'control')
        for bit in range(len(raw)*8):
            altered=bytearray(raw); altered[bit//8]^=1<<(bit%8)
            assert not valid_udp(src,dst,bytes(altered))
    assert fragment_sizes(4000,1500)==[(0,1480,True),(185,1480,True),(370,1040,False)]
    fragments=0
    for n,mtu in product(range(1,5001,7),(576,1280,1500)):
        f=fragment_sizes(n,mtu)
        assert sum(x[1] for x in f)==n
        assert all(size+20<=mtu and (not mf or size%8==0) for _,size,mf in f)
        assert all(off*8==sum(x[1] for x in f[:i]) for i,(off,_,_) in enumerate(f))
        fragments+=1
    assert ipaddress.ip_network('192.168.10.77/26',strict=False).network_address==ipaddress.ip_address('192.168.10.64')
    assert newer(0,0xffffffff) and not newer(0xffffffff,0) and not newer(1,1)
    assert not newer(0x80000000,0)
    assert fresh(0,0xffffffff,100,105,10,1)
    assert not fresh(1,0,100,110,10,1)
    assert not fresh(1,0,120,110,10,1)
    assert isclose(100e6*.002/8,25000)
    print(f'UDP checksum round trips={count}; single-bit corruptions=240; fragmentation cases={fragments}')
    print('IPv4 fragment offsets:',fragment_sizes(4000,1500))
    print('BDP at 100 Mbit/s, RTT 2 ms: 25000 bytes')

if __name__=='__main__':
    main()
