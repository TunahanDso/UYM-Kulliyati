"""Inspect actual ELF32 little-endian ARM image, not source text."""
import struct as s
import sys
from pathlib import Path

def check(path):
    blob=Path(path).read_bytes()
    assert blob[:7]==b"\x7fELF\x01\x01\x01"
    _,typ,machine,version,entry,phoff,shoff,flags,ehsize,phsize,phnum,shsize,shnum,shstr=s.unpack_from("<16sHHIIIIIHHHHHH",blob)
    assert typ==2 and machine==40 and version==1
    assert phsize==32 and shsize==40
    raw=[s.unpack_from("<10I",blob,shoff+i*shsize) for i in range(shnum)]
    def content(h):
        return blob[h[4]:h[4]+h[5]]
    def name(data,offset):
        return data[offset:data.index(b"\0",offset)].decode("ascii")
    strings=content(raw[shstr])
    sections={name(strings,h[0]):h for h in raw}
    symtab=sections[".symtab"]
    syms={}
    for i in range(0,symtab[5],symtab[9]):
        n,v,size,info,other,idx=s.unpack_from("<IIIBBH",blob,symtab[4]+i)
        syms[name(content(raw[symtab[6]]),n)]=v
    flash0,flash1=0x08008000,0x08038000
    ram0,stack_bottom,ram1=0x20000000,0x2001c000,0x20020000
    vector=sections[".isr_vector"]
    assert vector[3]==flash0 and vector[5]==64 and vector[8]>=256
    sp,reset=s.unpack_from("<II",content(vector))
    assert sp==syms["__stack_top"]==ram1 and sp%8==0
    assert reset==entry==syms["Reset_Handler"] and reset&1
    assert flash0<=reset-1<flash1
    assert syms["__stack_bottom"]==stack_bottom
    for key,typ_,size in ((".data",1,4),(".bss",8,4),
                          (".noinit",8,4),(".dma",8,1024)):
        h=sections[key]
        assert h[1]==typ_ and h[5]==size
        assert ram0<=h[3] and h[3]+h[5]<=stack_bottom
    assert sections[".dma"][3]%32==0
    assert sections[".data"][3]==syms["__data_start"]
    assert syms["__data_end"]-syms["__data_start"]==4
    assert syms["__bss_end"]-syms["__bss_start"]==4
    assert sections[".bss"][3]==syms["__bss_start"]
    assert s.unpack("<I",content(sections[".data"]))[0]==0x12345678
    assert syms["__ram_used_end"]<=stack_bottom
    loads=[s.unpack_from("<8I",blob,phoff+i*phsize) for i in range(phnum)]
    for ptype,offset,vaddr,paddr,filesz,memsz,pflags,align in loads:
        if ptype==1 and filesz:
            assert flash0<=paddr and paddr+filesz<=flash1
    assert any(p[0]==1 and p[2]==syms["__data_start"] and
               p[3]==syms["__data_load"] and p[4]==4 for p in loads)
    print(f"ch06: ELF ARM, MSP {sp:#010x}, reset {reset:#010x}, data LMA {syms['__data_load']:#010x}, RAM end {syms['__ram_used_end']:#010x}: PASS")
if __name__=="__main__":
    check(sys.argv[1])
