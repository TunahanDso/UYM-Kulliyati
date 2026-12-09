"""Independent record packing, prefix faults and ideal endurance budget."""
from pathlib import Path
from fractions import Fraction as F
import binascii
import struct
import csv
MASK=0xffffffff
def encode(gen,schema=2,z=2056,g=4000,limit=6000,t=800,ident=1):
    if schema==1:t=ident=0
    b=struct.pack("<4sIBBHHHHhI",b"UYC4",gen,schema,8 if schema==1 else 12,0,z,g,limit,t,ident)
    assert len(b)==24
    return b+struct.pack("<I4s",binascii.crc32(b),b"COMT")
def envelope(b):
    if len(b)!=32 or b[:4]!=b"UYC4" or b[28:]!=b"COMT" or not 1<=b[9]<=12 or b[10:12]!=bytes(2) or any(b[12+b[9]:24]):return False
    return int.from_bytes(b[24:28],"little")==binascii.crc32(b[:24])
def semantic(b):
    if not envelope(b) or b[8:10]!=bytes([2,12]):return False
    z,g,l,t,i=struct.unpack("<HHHhI",b[12:24])
    return 1<=z<=4094 and 1000<=g<=10000 and 1<=l<=6000 and -5000<=t<=5000 and i!=0
def select(a,b):
    va,vb=envelope(a),envelope(b)
    if not va:return b if vb else None
    if not vb:return a
    d=(int.from_bytes(a[4:8],"little")-int.from_bytes(b[4:8],"little"))&MASK
    if d==0:return a if a==b else None
    if d==0x80000000:return None
    return a if d<0x80000000 else b
def fmt(n,d):
    q=(n*1000000+d//2)//d
    a,b=divmod(q,1000000)
    return f"{a}.{b:06d}"
def main():
    assert binascii.crc32(b"123456789")==0xcbf43926
    count=0
    for old,new in [(encode(10),encode(11,limit=4000)),(encode(10),encode(11,3)),(encode(MASK),encode(0))]:
        for cut in range(33):
            b=new[:cut]+bytes([255])*(32-cut)
            chosen=select(old,b)
            assert chosen==(new if cut==32 else old)
            assert semantic(chosen)==(cut!=32 or new[8]==2)
            count+=1
    assert count==99
    assert not semantic(encode(1,1))
    assert 4000*(2306-2056)-800*(35-25)==992000
    assert 8192//32==256
    n=2*10000*255
    assert n==5100000 and F(n,86400)==F(2125,36)
    root=Path(__file__).resolve().parents[2]/"data"
    with (root/"ch26_endurance.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(["rate","journal_days","direct_days"])
        for rate in [1,10,60,1440,86400]:w.writerow([rate,fmt(n,rate),fmt(20000,rate)])
    print("ch26 PASS: 99 prefix faults, CRC32, schema and endurance")
if __name__=="__main__":main()
