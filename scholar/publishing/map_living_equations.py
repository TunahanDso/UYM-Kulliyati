"""Compiler-origin equation mapping for Living Book review; never publishes.
Use the PDF and SyncTeX emitted by the SAME successful isolated compilation.
Require unique geometry and a printed equation number, never guess by order.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from build_living_package import BOOK, COMMIT, digest, git, require, source_slice, tracked
from discover_living_materials import discover
from generated_living_data import capture,export_data

NUMBER=re.compile(r"\(\d+(?:\.\d+){0,4}\)")
def parse_sync(raw):
    results=[]
    record={}
    for line in raw.splitlines()+["Output:"]:
        if line.startswith("Output:"):
            if all(k in record for k in ("Page","h","v","W","H")):
                try:
                    page=int(record["Page"]);x,y,w,h=(float(record[k]) for k in ("h","v","W","H"))
                    if page>0 and all(math.isfinite(n) for n in (x,y,w,h)) and w>0 and h>0:
                        results.append((page,x,y-h,x+w,y))
                except ValueError:pass
            record={}
        elif ":" in line:
            k,v=line.split(":",1)
            if k in ("Page","h","v","W","H"):record[k]=v
    return list(dict.fromkeys(results))

def query(pdf,source,line):
    result=subprocess.run(["synctex","view","-i",f"{line}:0:{source}","-o",str(pdf)],cwd=pdf.parent,capture_output=True,text=True,timeout=10)
    return parse_sync(result.stdout) if result.returncode==0 else []

class GeometryHTML(HTMLParser):
    """Poppler XHTML can contain malformed text; tolerate text, not geometry."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pages=[];self.page=None;self.word=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="page":
            require(self.page is None,"nested page")
            self.page=(float(a["width"]),float(a["height"]),[])
        elif tag=="word" and self.page is not None:
            require(self.word is None,"nested word")
            self.word=[[],*(float(a[k]) for k in ("xmin","ymin","xmax","ymax"))]
    def handle_data(self,data):
        if self.word is not None:self.word[0].append(data)
    def handle_endtag(self,tag):
        if tag=="word" and self.word is not None:
            self.page[2].append(("".join(self.word[0]),*self.word[1:]));self.word=None
        elif tag=="page":
            require(self.page is not None and self.word is None,"incomplete page")
            self.pages.append(self.page);self.page=None

def parse_geometry(raw,expected_pages):
    text=raw.decode("utf-8",errors="replace")
    # XML 1.0 forbids some characters found in extracted PDF text.
    cleaned=re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]","\ufffd",text)
    pages=[]
    try:
        root=ET.fromstring(cleaned)
        for p in root.iter():
            if p.tag.rsplit("}",1)[-1]!="page":continue
            w,h=float(p.attrib["width"]),float(p.attrib["height"])
            words=[]
            for n in p.iter():
                if n.tag.rsplit("}",1)[-1]=="word":
                    words.append((n.text or "",*(float(n.attrib[k]) for k in ("xMin","yMin","xMax","yMax"))))
            pages.append((w,h,words))
    except ET.ParseError:
        parser=GeometryHTML();parser.feed(cleaned);parser.close()
        require(parser.page is None and parser.word is None,"incomplete Poppler geometry")
        pages=parser.pages
    require(len(pages)==expected_pages and expected_pages>0,"PDF page count differs from extracted geometry")
    for w,h,words in pages:
        require(math.isfinite(w) and math.isfinite(h) and w>0 and h>0,"invalid page geometry")
        for _,x0,y0,x1,y1 in words:
            require(all(math.isfinite(n) for n in (x0,y0,x1,y1)) and x0<=x1 and y0<=y1,"invalid word geometry")
    return pages

def pdf_words(pdf):
    raw=subprocess.check_output(["pdftotext","-bbox-layout",str(pdf),"-"],timeout=120)
    info=subprocess.check_output(["pdfinfo",str(pdf)],timeout=30,env={**__import__("os").environ,"LC_ALL":"C"}).decode("utf-8",errors="replace")
    count=re.search(r"^Pages:\s*(\d+)\s*$",info,re.M)
    require(count is not None,"PDF page count unavailable")
    return parse_geometry(raw,int(count.group(1)))

def overlap(a,b):
    return max(0,min(a[3],b[3])-max(a[1],b[1]))

def choose_equation(samples,pages):
    """Two independent source queries must corroborate a single printed number."""
    if len(samples)<2 or any(not s for s in samples):return None,"missing compiler geometry"
    options=[]
    for boxes in samples:
        hits={}
        for page,x0,y0,x1,y1 in boxes:
            if not 1<=page<=len(pages):continue
            W,H,words=pages[page-1]
            if not (0<=x0<x1<=W+2 and H*.04<y0<y1<H*.97 and 5<=y1-y0<=H*.23 and x1-x0<=W*.9):continue
            for t,a,b,c,d in words:
                if NUMBER.fullmatch(t) and c>W*.70 and a>=x0-5 and c<=x1+12 and overlap((x0,y0,x1,y1),(a,b,c,d))>=min(2,(d-b)*.5):
                    key=(page,t,round(a,2),round(b,2))
                    # Include the whole compiler box (limits, fraction and equation number).
                    hits.setdefault(key,[]).append((min(x0,a),min(y0,b),max(x1,c),max(y1,d)))
        options.append(hits)
    common=set(options[0]).intersection(*(set(x) for x in options[1:]))
    if len(common)!=1:return None,"no unique corroborated equation number"
    key=next(iter(common));page,number,_,_=key
    boxes=[box for h in options for box in h[key]]
    W,H,_=pages[page-1]
    x0=max(0,min(b[0] for b in boxes)-6);y0=max(0,min(b[1] for b in boxes)-5)
    x1=min(W,max(b[2] for b in boxes)+6);y1=min(H,max(b[3] for b in boxes)+5)
    if y1-y0>H*.25:return None,"oversized compiler region"
    return {"page":page,"number":number,"rect":[x0/W,y0/H,(x1-x0)/W,(y1-y0)/H]},""

def asset_inventory(repo,book,source,exclude=()):
    from build_living_package import MEDIA, MAX_BLOB, read_source
    files=tracked(repo,source,book)
    roles={"code":"experiment","simulations":"experiment","labs":"experiment","experiments":"experiment","data":"data","datasets":"data","figures":"figure","graphics":"figure","models":"model","cad":"model","audio":"audio"}
    out=[]
    for path in sorted(files):
        if path in exclude:continue
        role=roles.get(path.split("/")[0]);media=MEDIA.get(Path(path).suffix.lower())
        if not role or not media:continue
        size=int(git(repo,"cat-file","-s",files[path]))
        if not 0<size<=MAX_BLOB:continue
        raw=read_source(repo,source,book,files,path)
        out.append({"id":"asset-"+digest(path.encode())[:24],"path":path,"role":role,"media_type":media,"sha256":digest(raw),"bytes":size,"review":"required"})
    return out

def map_book(repo,book,source,pdf):
    require(BOOK.fullmatch(book) and COMMIT.fullmatch(source),"invalid source identity")
    require(git(repo,"rev-parse","HEAD").decode().strip()==source,"source checkout differs from compiler commit")
    generated=capture(repo,book,source)
    pdf=pdf.resolve()
    root=(repo/"books"/book).resolve()
    require(pdf.parent==root and pdf.name=="main.pdf" and pdf.with_suffix(".synctex.gz").is_file(),"same-build PDF and SyncTeX required")
    pages=pdf_words(pdf);files=tracked(repo,source,book)
    candidates=discover(repo,book,source)["candidates"]
    mapped=[];unmapped=[];counts=Counter();occurrences=Counter()
    for c in candidates:
        ref=c["source"];kind=c["kind"];raw=source_slice(repo,source,book,files,ref)
        label=re.search(r"\\label\{([A-Za-z0-9_.:-]{1,80})\}",raw)
        fingerprint=digest((ref["file"]+"\0"+ref["sha256"]).encode())[:24]
        occurrences[fingerprint]+=1
        identity="source-"+fingerprint+"-"+str(occurrences[fingerprint])
        if label:identity="label-"+label.group(1)
        if kind!="formula" or c["environment"]!="equation":
            unmapped.append({**c,"id":identity,"reason":"requires visual/source mapping or unsupported equation environment"});counts["deferred"]+=1;continue
        # End-of-equation and final nonempty body line frequently carry the actual math list.
        # Never query the preceding prose or opening environment as a substitute.
        lines=raw.splitlines()
        inner=[ref["start"]+i for i in range(1,len(lines)-1) if lines[i].strip() and not lines[i].lstrip().startswith("%") and not lines[i].lstrip().startswith(r"\label")]
        if not inner:
            unmapped.append({**c,"id":identity,"reason":"no independent body line"});counts["deferred"]+=1;continue
        queries=[inner[-1],ref["end"]]
        samples=[query(pdf,ref["file"],line) for line in queries]
        result,why=choose_equation(samples,pages)
        if not result:
            unmapped.append({**c,"id":identity,"reason":why});counts["ambiguous"]+=1;continue
        mapped.append({"id":identity,"kind":"formula","page":result["page"],"rect":result["rect"],"title":"Denklem "+result["number"],"description":c["context_candidate"],"source":ref,"evidence":{"method":"synctex+printed-number","query_lines":queries,"number":result["number"]}})
    # Two different source fragments cannot claim the same rendered equation.
    duplicate=Counter((m["page"],m["evidence"]["number"]) for m in mapped)
    id_counts=Counter(m["id"] for m in mapped)
    clean=[]
    for m in mapped:
        if duplicate[(m["page"],m["evidence"]["number"])]!=1 or id_counts[m["id"]]!=1:
            unmapped.append({**m,"reason":"duplicate rendered identity"});counts["ambiguous"]+=1
        else:clean.append(m)
    counts["mapped"]=len(clean)
    return {"schema_version":1,"book_id":book,"source_commit":source,"pdf_sha256":digest(pdf.read_bytes()),"pages":len(pages),"state":"review_required","elements":clean,"assets":[],"asset_candidates":asset_inventory(repo,book,source,{a["path"] for a in generated}),"generated_data":generated,"unmapped":unmapped,"counts":dict(counts),"candidate_count":len(candidates)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("repo","book","source","pdf","out"):p.add_argument("--"+k,required=True)
    a=p.parse_args();report=map_book(Path(a.repo).resolve(),a.book,a.source,Path(a.pdf))
    export_data(Path(a.repo).resolve(),a.book,a.source,report["generated_data"],Path(a.out).parent/"generated-data")
    Path(a.out).write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"book":a.book,"pages":report["pages"],"counts":report["counts"],"asset_candidates":len(report["asset_candidates"])},ensure_ascii=False))
if __name__=="__main__":main()
