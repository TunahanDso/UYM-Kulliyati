"""UYM-F1 educational reference; no production security claim."""
from itertools import combinations

def crc(data,width=16,poly=0x1021,init=0xffff,ref=False,xorout=0):
    mask=(1<<width)-1
    top=1<<(width-1)
    if ref:
        poly=int(f"{poly:0{width}b}"[::-1],2)
    reg=init
    for b in data:
        reg ^= b if ref else b<<(width-8)
        for _ in range(8):
            reg=((reg>>1)^poly if reg&1 else reg>>1) if ref else (((reg<<1)^poly if reg&top else reg<<1)&mask)
    return reg^xorout

def remainder(m,g):
    while m.bit_length()>=g.bit_length():
        m ^= g<<(m.bit_length()-g.bit_length())
    return m

def hamming(d):
    b=[0]*8
    for j,k in enumerate((3,5,6,7)):
        b[k]=(d>>(3-j))&1
    for p in (1,2,4):
        b[p]=sum(b[k] for k in range(1,8) if k&p)&1
    return sum(b[k]<<(k-1) for k in range(1,8))

def secded(c):
    return c|((c.bit_count()&1)<<7)

def decode(c):
    s=0
    for k in range(1,8):
        if c&(1<<(k-1)): s^=k
    odd=c.bit_count()&1
    if s and not odd: return None
    if odd: c ^= 1<<((s-1) if s else 7)
    return c

def body(payload,seq=0,kind=1):
    if len(payload)>64: raise ValueError("length")
    h=bytes((1,kind))+seq.to_bytes(2,"little")+len(payload).to_bytes(2,"little")+payload
    return h+crc(h).to_bytes(2,"big")

def wire(b):
    return b"\x7e"+bytes(v for x in b for v in ((0x7d,x^0x20) if x in (0x7d,0x7e) else (x,)))+b"\x7e"

def valid(b):
    return 8<=len(b)<=72 and b[0]==1 and int.from_bytes(b[4:6],"little")==len(b)-8 and crc(b[:-2])==int.from_bytes(b[-2:],"big")

class Parser:
    def __init__(self):
        self.state="SEARCH"
        self.buf=bytearray()
    def reset(self):
        self.state="SEARCH"
        self.buf.clear()
    def feed(self,data):
        out=[]
        for x in data:
            if x==0x7e:
                if self.state=="FRAME" and valid(self.buf): out.append(bytes(self.buf))
                self.buf.clear()
                self.state="FRAME"
                continue
            if self.state in ("SEARCH","DROP"): continue
            if self.state=="ESCAPE":
                if x not in (0x5d,0x5e):
                    self.buf.clear(); self.state="DROP"; continue
                x^=0x20
                self.state="FRAME"
            elif x==0x7d:
                self.state="ESCAPE"; continue
            if len(self.buf)==72:
                self.buf.clear(); self.state="DROP"; continue
            self.buf.append(x)
        return out

def main():
    v=b"123456789"
    assert crc(v,8,7,0)==0xf4
    assert crc(v)==0x29b1
    assert crc(v,16,0x8005,0xffff,True)==0x4b37
    assert crc(v,32,0x04c11db7,0xffffffff,True,0xffffffff)==0xcbf43926
    assert remainder(0b1101000,0b1011)==1
    assert remainder(0b1101001,0b1011)==0
    single=double=0
    for d in range(16):
        c=secded(hamming(d))
        assert decode(c)==c
        for i in range(8):
            assert decode(c^(1<<i))==c; single+=1
        for i,j in combinations(range(8),2):
            assert decode(c^(1<<i)^(1<<j)) is None; double+=1
    b=body(b"\x7e\x7d\x00ABC",42)
    assert valid(b)
    def corrupted(indices):
        a=bytearray(b)
        for i in indices: a[i//8]^=1<<(i%8)
        return a
    bits=len(b)*8
    for i in range(bits): assert not valid(corrupted([i]))
    for i,j in combinations(range(bits),2): assert not valid(corrupted([i,j]))
    w=wire(b)
    for k in range(len(w)+1):
        p=Parser()
        assert p.feed(w[:k])+p.feed(w[k:])==[b]
    bad=bytearray(b); bad[-1]^=1
    length=bytearray(b[:-2]); length[4]=63; length+=crc(length).to_bytes(2,"big")
    assert not valid(length)
    for noise in (wire(bad),b"\x7e\x7d\x7e",b"\x7e\x7d\x01\x7e",b"\x7e"+b"a"*73,wire(length)):
        assert Parser().feed(noise+w)==[b]
    assert Parser().feed(w+w)==[b,b]
    assert Parser().feed(wire(body(b"")))==[body(b"")]
    assert Parser().feed(wire(body(bytes([0x7e])*64)))==[body(bytes([0x7e])*64)]
    print(f"SECDED singles={single} doubles={double}; frame bits={bits}, doubles={bits*(bits-1)//2}; split points={len(w)+1}")
if __name__=="__main__":
    main()
