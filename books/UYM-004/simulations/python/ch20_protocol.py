"""Fixed 24-byte record, bounded COBS framing and bandwidth model."""
from pathlib import Path
import binascii
import csv
import struct

def encode(raw):
    assert len(raw)==24
    out=bytearray([0])
    mark=0
    count=1
    for v in raw:
        if v==0:
            out[mark]=count
            mark=len(out)
            out.append(0)
            count=1
        else:
            out.append(v)
            count+=1
    out[mark]=count
    return bytes(out)

def decode(encoded):
    if len(encoded)!=25 or 0 in encoded:
        return None
    out=bytearray()
    i=0
    while i<len(encoded):
        count=encoded[i]
        i+=1
        stop=i+count-1
        if stop>len(encoded):
            return None
        out.extend(encoded[i:stop])
        i=stop
        if i<len(encoded):
            out.append(0)
        if len(out)>24:
            return None
    return bytes(out) if len(out)==24 else None

class Parser:
    def __init__(self):
        self.buf=bytearray()
        self.discard=False
    def feed(self,chunk):
        frames=[]
        for v in chunk:
            if v==0:
                if not self.discard:
                    result=decode(self.buf)
                    if result is not None:
                        frames.append(result)
                self.buf.clear()
                self.discard=False
            elif not self.discard:
                if len(self.buf)==25:
                    self.buf.clear()
                    self.discard=True
                else:
                    self.buf.append(v)
            assert len(self.buf)<=25
        return frames

def main():
    root=Path(__file__).resolve().parents[2]/"data"
    root.mkdir(parents=True,exist_ok=True)
    assert binascii.crc_hqx(b"123456789",65535)==0x29b1
    raw=struct.pack("<BBBBHHIIIh",165,90,1,1,2,0,7,0xffffffff,0xfffffff0,-1234)
    raw+=struct.pack("<H",binascii.crc_hqx(raw,65535))
    frame=encode(raw)+b"\x00"
    assert len(frame)==26
    for split in range(27):
        parser=Parser()
        assert parser.feed(frame[:split])+parser.feed(frame[split:])==[raw]
    assert Parser().feed(frame+frame)==[raw,raw]
    assert Parser().feed(b"\x01"*26+b"\x00"+frame)==[raw]
    assert Parser().feed(b"\xff"*25+b"\x00"+frame)==[raw]
    for i in range(24):
        a=bytearray([1]*24)
        a[i]=0
        assert decode(encode(a))==a
    assert decode(encode(bytes(24)))==bytes(24)
    (root/"ch20_golden.hex").write_text(raw.hex(" ")+"\n",encoding="ascii")
    with (root/"ch20_bandwidth.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["rate","uart115","uart921"])
        for rate in range(0,501,25):
            w.writerow([rate,f"{260*rate/115200*100:.6f}",f"{260*rate/921600*100:.6f}"])
    assert 2.25<260/115200*1000<2.26
    print("ch20 PASS: CRC golden vector, 27 stream splits, overflow/resync, bandwidth")

if __name__=="__main__":
    main()
