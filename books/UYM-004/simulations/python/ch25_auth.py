"""Host HMAC reference; test keys only, not a deployed security protocol."""
from pathlib import Path
import binascii
import csv
import hashlib
import hmac
import struct
from fractions import Fraction
MASK=0xffffffff
DOMAIN=b"UYM004-CMD-AUTH-V1"
KEY=bytes(range(32)) # public test key, NEVER production
CTX=bytes(range(16))
def mac(raw,key=KEY,ctx=CTX,direction=b"\x01"):
    assert len(ctx)==16 and len(direction)==1
    return hmac.new(key,DOMAIN+direction+ctx+raw,hashlib.sha256).digest()
def frame(session,seq,stamp,ma):
    raw=struct.pack("<BBBBHHIIIh",165,90,1,1,2,0,session,seq,stamp,ma)
    return raw+struct.pack("<H",binascii.crc_hqx(raw,65535))
def wrap(raw,key=KEY,ctx=CTX,direction=b"\x01"):
    return raw+mac(raw,key,ctx,direction)
class Receiver:
    def __init__(self,session=7,seq=0,ctx=CTX):
        self.session=session
        self.seq=seq
        self.ctx=ctx
        self.closed=False
    def accept(self,packet,now):
        if self.closed or len(packet)!=56:return None
        raw,tag=packet[:24],packet[24:]
        if not hmac.compare_digest(mac(raw,ctx=self.ctx),tag):return None
        if raw[:8]!=bytes([165,90,1,1,2,0,0,0]):return None
        if binascii.crc_hqx(raw[:22],65535)!=int.from_bytes(raw[22:],"little"):return None
        session,seq,stamp,ma=struct.unpack("<IIIh",raw[8:22])
        if session!=self.session or seq!=self.seq or ((now-stamp)&MASK)>19900 or not -6000<=ma<=6000:return None
        if seq==MASK:self.closed=True
        else:self.seq+=1
        return ma
def fmt(n,d):
    q=(n*1000000+d//2)//d
    whole,frac=divmod(q,1000000)
    return f"{whole}.{frac:06d}"
def main():
    assert hmac.new(bytes([11])*20,b"Hi There",hashlib.sha256).hexdigest()=="b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7"
    raw=frame(7,0,1000,-1234)
    packet=wrap(raw)
    r=Receiver()
    for bit in range(448):
        bad=bytearray(packet);bad[bit//8]^=1<<(bit%8)
        assert r.accept(bytes(bad),1000) is None and r.seq==0
    for bad in (wrap(raw,key=bytes(32)),wrap(raw,ctx=bytes(16)),wrap(raw,direction=b"\x02"),packet[:-1],packet+b"\x00"):
        assert r.accept(bad,1000) is None and r.seq==0
    for s,q,t,ma in [(8,0,1000,0),(7,1,1000,0),(7,0,1001,0),(7,0,1000,6001),(7,0,1000,-6001)]:
        assert r.accept(wrap(frame(s,q,t,ma)),1000) is None and r.seq==0
    assert r.accept(packet,20901) is None and r.seq==0
    assert r.accept(packet,20900)==-1234 and r.seq==1
    assert r.accept(packet,20900) is None and r.seq==1
    last=Receiver(seq=MASK)
    assert last.accept(wrap(frame(7,MASK,0xfffffff0,0)),10)==0 and last.closed
    assert last.accept(wrap(frame(7,0,10,0)),10) is None
    root=Path(__file__).resolve().parents[2]/"data"
    with (root/"ch25_bandwidth.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["rate","plain_pct","auth_pct"])
        for rate in range(0,201,10):
            p=rate*260*100;a=rate*580*100
            assert Fraction(a,115200)==Fraction(rate*58*10*100,115200)
            w.writerow([rate,fmt(p,115200),fmt(a,115200)])
    print("ch25 PASS: RFC4231, 448 single-bit mutations, replay/context/semantic checks")
if __name__=="__main__":main()
