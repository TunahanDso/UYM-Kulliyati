"""Generate deterministic original geometric Scholar icon, no external assets."""
import pathlib, struct, zlib
out = pathlib.Path(__file__).resolve().parents[1] / "src-tauri" / "icons"
out.mkdir(parents=True, exist_ok=True)
n=128
def pixel(x,y):
    gold=(184,148,80,255)
    navy=(16,30,50,255)
    if 25<=x<=102 and 35<=y<=89:
        if 59<=x<=68 or y in range(35,40) or y in range(85,90) or x in range(25,30) or x in range(98,103):
            return gold
    if 37<=x<=52 or 76<=x<=91:
        if y in range(50,54) or y in range(62,66) or y in range(74,78): return gold
    return navy
raw=b"".join(b"\0"+bytes(c for x in range(n) for c in pixel(x,y)) for y in range(n))
def chunk(kind,data):
    return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",n,n,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(raw))+chunk(b"IEND",b"")
(out/"icon.png").write_bytes(png)
(out/"icon.ico").write_bytes(struct.pack("<HHHBBBBHHII",0,1,1,n,n,0,0,1,32,len(png),22)+png)
