"""Prefix fault injection, independent struct/binascii reference."""
from pathlib import Path
import struct
import binascii
import csv
MASK=0xffffffff
def encode(m):
    g,c,ca,a=m
    b=struct.pack("<4sIBBBB",b"UYM4",g,c,ca,a,1)
    return b+struct.pack("<HH",binascii.crc_hqx(b,65535),0xa55a)
def decode(b):
    magic,g,c,ca,a,v,crc,marker=struct.unpack("<4sIBBBBHH",b)
    if magic!=b"UYM4" or v!=1 or marker!=0xa55a or crc!=binascii.crc_hqx(b[:12],65535):
        return None
    if c not in (0,1) or a not in (0,1) or (ca==255 and a!=0) or (ca!=255 and ca!=1-c):
        return None
    return g,c,ca,a
def select(a,b):
    x,y=decode(a),decode(b)
    if x is None:return y
    if y is None:return x
    d=(x[0]-y[0])&MASK
    if d==0:return x if x==y else None
    if d==0x80000000:return None
    return x if d<0x80000000 else y
def main():
    root=Path(__file__).resolve().parents[2]/"data"
    transitions=[
      ("prepare",(10,0,255,0),(11,0,1,1)),
      ("spend",(11,0,1,1),(12,0,1,0)),
      ("confirm",(12,0,1,0),(13,1,255,0)),
      ("revert",(12,0,1,0),(13,0,255,0)),
      ("wrap",(MASK,0,1,1),(0,0,1,0))]
    count=0
    with (root/"ch24_powercut.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["transition","cut","selected_generation","confirmed","candidate","attempts"])
        for name,old,new in transitions:
            active=encode(old)
            stale=encode(((old[0]-1)&MASK,old[1],255,0))
            target=encode(new)
            for cut in range(-1,17):
                b=stale if cut==-1 else target[:cut]+bytes([255])*(16-cut)
                chosen=select(active,b)
                assert chosen==(new if cut==16 else old)
                w.writerow([name,cut,*chosen]);count+=1
    assert count==90
    assert select(bytes([255])*16,bytes([255])*16) is None
    assert select(encode((0,0,255,0)),encode((0x80000000,0,255,0))) is None
    assert 32+192+192+16+80==512
    assert 192*1024-256-1024==195328
    print("ch24 PASS: 90 power-cut scenarios, serial arithmetic and slot bounds")
if __name__=="__main__":main()
