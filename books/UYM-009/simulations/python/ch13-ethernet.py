"""UYM-009 ch13: untagged Ethernet frame and ideal egress models."""
import struct
import zlib
from math import isclose
from itertools import product

def frame(dst, src, etype, payload):
    if len(dst)!=6 or len(src)!=6 or src[0]&1 or not 1536<=etype<=65535 or len(payload)>1500:
        raise ValueError('frame fields')
    body=dst+src+struct.pack('>H',etype)+payload.ljust(46,b'\0')
    return body+zlib.crc32(body).to_bytes(4,'little')

def valid(data):
    return 64<=len(data)<=1518 and zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')

def occupancy(payload, rate):
    if not 0<=payload<=1500 or rate<=0: raise ValueError('budget')
    return 8*(max(46,payload)+38)/rate

def fifo(arrivals, rate):
    # arrivals: (time in seconds, payload length); sorted by arrival
    free=0.0
    result=[]
    for a,n in arrivals:
        start=max(a,free)
        free=start+occupancy(n,rate)
        result.append((start,free,start-a))
    return result

class Bridge:
    def __init__(self, ports, age):
        self.ports=set(ports); self.age=age; self.fdb={}
    def forward(self, ingress, src, dst, now):
        if ingress not in self.ports or len(src)!=6 or len(dst)!=6 or src[0]&1:
            raise ValueError('port or address')
        self.fdb={k:v for k,v in self.fdb.items() if now-v[1]<self.age}
        self.fdb[src]=(ingress,now)
        if dst[0]&1 or dst not in self.fdb:
            return self.ports-{ingress}
        port=self.fdb[dst][0]
        return {port} if port!=ingress else set()

def main():
    dst=bytes.fromhex('020000000002'); src=bytes.fromhex('020000000001')
    cases=0
    for n in range(1501):
        data=frame(dst,src,0x88b5,bytes([n%256])*n)
        assert len(data)==max(n,46)+18 and valid(data)
        assert data[14:14+n]==bytes([n%256])*n
        cases+=1
    base=frame(dst,src,0x88b5,b'example')
    for i in range(len(base)*8):
        b=bytearray(base); b[i//8]^=1<<(i%8)
        assert not valid(b)
    assert zlib.crc32(b'123456789')==0xcbf43926
    for rate,n in product((10e6,100e6,1e9),(0,46,100,1500)):
        assert isclose(occupancy(n,rate)*rate/8,max(n,46)+38)
    assert isclose(occupancy(1500,100e6),123.04e-6)
    assert isclose(occupancy(46,100e6),6.72e-6)
    trace=fifo([(0,1500),(0,46),(0,46),(0,46)],100e6)
    assert isclose(trace[-1][2],136.48e-6)
    b=Bridge({1,2,3},10)
    assert b.forward(1,src,dst,0)=={2,3}
    assert b.forward(2,dst,src,1)=={1}
    assert b.forward(1,src,dst,2)=={2}
    assert b.forward(3,dst,src,3)=={1}
    assert b.forward(1,src,dst,4)=={3}
    assert b.forward(1,src,dst,14)=={2,3}
    print(f'frame sizes={cases}; single-bit corruptions={len(base)*8}; bridge checks=6; rate/size cases=12')
    print(f'min/max occupancy at 100 Mb/s: {occupancy(46,100e6)*1e6:.2f}/{occupancy(1500,100e6)*1e6:.2f} us')
    print(f'last queue wait: {trace[-1][2]*1e6:.2f} us')
if __name__=='__main__':
    main()
