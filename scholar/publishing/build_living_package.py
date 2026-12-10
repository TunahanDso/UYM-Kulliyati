"""Build immutable, release-bound Living Book packages from reviewed source mappings.

No execution of book code or LaTeX. Run only after the independent PDF verifier.
The source archive is editorial-only; the reader package exposes selected assets.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import subprocess

BOOK = re.compile(r"UYM-(?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2})")
SHA = re.compile(r"[a-f0-9]{64}")
COMMIT = re.compile(r"[a-f0-9]{40}")
VERSION = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)")
MAX_MANIFEST = 2 * 1024 * 1024
MAX_BLOB = 32 * 1024 * 1024
MAX_TOTAL = 512 * 1024 * 1024
MEDIA = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".svg": "image/svg+xml",
    ".csv": "text/csv", ".json": "application/json", ".txt": "text/plain",
    ".py": "text/plain", ".c": "text/plain", ".h": "text/plain",
    ".cpp": "text/plain", ".rs": "text/plain", ".cs": "text/plain",
    ".m": "text/plain", ".jl": "text/plain", ".s": "text/plain",
    ".step": "application/octet-stream", ".stp": "application/octet-stream",
    ".stl": "application/octet-stream", ".glb": "model/gltf-binary",
    ".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".m4a": "audio/mp4",
    ".wav": "audio/wav", ".pdf": "application/pdf",
}
ROLES = {"figure", "graph", "experiment", "data", "model", "audio", "content"}
def require(ok, message):
    if not ok:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()

def relative(path):
    require(isinstance(path,str) and len(path)<=300 and "\\" not in path and "\x00" not in path, "invalid path")
    p=PurePosixPath(path)
    require(not p.is_absolute() and path==p.as_posix() and all(x not in ("..",".","") for x in p.parts) and bool(p.parts), "invalid path")
    return path

def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args],timeout=120)

def tracked(repo,commit,book):
    raw=git(repo,"ls-tree","-rz","--full-tree",commit,"--","books/"+book)
    result={}
    for row in raw.split(b"\0"):
        if not row:continue
        meta,name=row.split(b"\t",1)
        mode,kind,oid=meta.decode().split()
        if mode not in ("100644","100755") or kind!="blob":continue
        result[name.decode().removeprefix("books/"+book+"/")]=oid
    return result

def read_source(repo,commit,book,files,path):
    path=relative(path)
    require(path in files,"source not tracked as a regular file")
    size=int(git(repo,"cat-file","-s",files[path]))
    require(0<size<=MAX_BLOB,"source too large or empty")
    return git(repo,"cat-file","blob",files[path])

def source_slice(repo,commit,book,files,ref):
    path=relative(ref["file"])
    require(path.endswith(".tex"),"material source must be LaTeX")
    lines=read_source(repo,commit,book,files,path).decode("utf-8").splitlines(keepends=True)
    a,b=ref["start"],ref["end"]
    require(type(a) is int and type(b) is int and 1<=a<=b<=len(lines) and b-a<=2000,"invalid source line range")
    raw="".join(lines[a-1:b])
    require(digest(raw.encode())==ref.get("sha256"),"source excerpt digest mismatch")
    return raw

def rect_ok(rect):
    return (isinstance(rect,list) and len(rect)==4 and all(type(n) in (int,float) and math.isfinite(n) for n in rect)
            and 0<=rect[0]<1 and 0<=rect[1]<1 and rect[2]>0 and rect[3]>0
            and rect[0]+rect[2]<=1.00000001 and rect[1]+rect[3]<=1.00000001)

def reading_pages(repo,source,book,files,mapping,elements,pages):
    """Opt-in, editorially complete pages. Plain prose must match the source exactly.
    Unsupported TeX stays in PDF mode rather than being silently stripped."""
    by_id={e["id"]:e for e in elements};seen=set();result=[]
    for p in mapping.get("reading_pages",[]):
        page=p["page"];require(type(page) is int and 1<=page<=pages and page not in seen and p.get("coverage")=="complete_reviewed","invalid native page")
        seen.add(page);blocks=[];used=set();total=0
        require(isinstance(p["blocks"],list) and 0<len(p["blocks"])<=150,"invalid page blocks")
        for b in p["blocks"]:
            kind=b["kind"]
            if kind=="material":
                identifier=b["element_id"];e=by_id.get(identifier)
                require(e is not None and e["page"]==page and identifier not in used,"wrong page material")
                used.add(identifier);blocks.append({"kind":kind,"element_id":identifier});continue
            require(kind in ("paragraph","heading","code"),"unsupported reading block")
            raw=source_slice(repo,source,book,files,b["source"]).strip()
            if kind=="heading":
                m=re.fullmatch(r"\\(?:chapter|section|subsection|subsubsection)\*?\{([^{}\\]+)\}",raw)
                require(m is not None,"unsupported native heading");raw=m.group(1)
            elif kind=="code":
                m=re.fullmatch(r"\\begin\{(verbatim|lstlisting)\}(?:\[[^\]\n]*\])?\s*\n(.*?)\n\\end\{\1\}",raw,re.S)
                require(m is not None,"unsupported code block");raw=m.group(2)
            else:
                require(not re.search(r"[\\{}$%&#_~^]",raw),"unsupported prose markup; retain PDF")
                raw=" ".join(raw.split())
            require(0<len(raw)<=16000 and raw==b.get("text"),"native text differs from source")
            total+=len(raw);require(total<=100000,"native page text limit")
            blocks.append({"kind":kind,"text":raw,"source":b["source"]})
        require(used=={e["id"] for e in elements if e["page"]==page},"native page omits mapped materials")
        result.append({"page":page,"coverage":"complete_reviewed","blocks":blocks})
    return sorted(result,key=lambda x:x["page"])

def build(repo,book,version,pdf,receipt,mapping,out,review_dir=None,*,qa_only=False):
    require(BOOK.fullmatch(book) and VERSION.fullmatch(version),"invalid release identity")
    source=receipt.get("source","")
    require(receipt.get("state")=="verified_candidate" and receipt.get("book")==book and COMMIT.fullmatch(source),"verified PDF receipt required")
    pdf_bytes=pdf.read_bytes()
    pdf_hash=digest(pdf_bytes)
    require(0<len(pdf_bytes)<=MAX_BLOB and pdf_bytes.startswith(b"%PDF-") and receipt["artifact"]["sha256"]==pdf_hash and receipt["artifact"]["bytes"]==len(pdf_bytes),"PDF receipt mismatch")
    pages=receipt["pages"]
    require(type(pages) is int and pages>0,"invalid page count")
    require(mapping.get("state")==("qa_only" if qa_only else "approved"),"editorially approved mapping required (or isolated QA-only invocation)")
    require(mapping.get("schema_version")==1 and mapping.get("source_commit")==source and mapping.get("pdf_sha256")==pdf_hash and mapping.get("book_id")==book,"reviewed map does not match exact release")
    require(git(repo,"rev-parse",source+"^{commit}").decode().strip()==source,"invalid source commit")
    files=tracked(repo,source,book)
    require("main.tex" in files,"missing book source")
    from reviewed_living_assets import ReviewedAssets
    reviewed=ReviewedAssets.load(repo,book,source,receipt,mapping,review_dir) if any(a.get("origin")=="verified_build" for a in mapping.get("assets",[])) else None
    out.mkdir(parents=True,exist_ok=False)
    (out/"blobs").mkdir()
    assets=[]; by_id={}; total=0
    for a in mapping.get("assets",[]):
        identifier=a["id"];role=a["role"];path=relative(a["path"])
        require(re.fullmatch(r"[A-Za-z0-9_.-]{1,100}",identifier) and identifier not in by_id and role in ROLES,"invalid or duplicate asset")
        media=MEDIA.get(PurePosixPath(path).suffix.lower())
        require(media is not None,"unsupported asset type")
        origin=a.get("origin","git")
        require(origin in ("git","verified_build"),"invalid asset origin")
        provenance=None
        if origin=="verified_build":
            require(reviewed is not None,"verified build archive required")
            data,provenance=reviewed.read(a,media)
        else:
            data=read_source(repo,source,book,files,path)
        sha=digest(data)
        require(sha==a.get("sha256"),"asset digest mismatch")
        total+=len(data);require(total<=MAX_TOTAL,"package asset limit")
        blob=out/"blobs"/sha
        if not blob.exists():blob.write_bytes(data)
        item={"id":identifier,"role":role,"name":PurePosixPath(path).name,"source_path":path,"sha256":sha,"bytes":len(data),"media_type":media}
        if provenance is not None:item["provenance"]=provenance
        assets.append(item);by_id[identifier]=item
    elements=[]; ids=set()
    for e in mapping.get("elements",[]):
        identifier=e["id"];kind=e["kind"];page=e["page"];rect=e["rect"]
        require(re.fullmatch(r"[A-Za-z0-9_.:-]{1,120}",identifier) and identifier not in ids and kind in ("formula","figure","graph","box"),"invalid or duplicate element")
        require(type(page) is int and 1<=page<=pages and rect_ok(rect),"invalid element location")
        title=e["title"];desc=e.get("description","")
        require(isinstance(title,str) and 0<len(title)<=200 and isinstance(desc,str) and len(desc)<=500,"invalid description")
        raw=source_slice(repo,source,book,files,e["source"])
        item={"id":identifier,"kind":kind,"page":page,"rect":rect,"title":title,"description":desc,"source":e["source"]}
        if kind=="formula":
            # Deliberately narrow: only a reviewed, complete equation/displaymath environment.
            m=re.fullmatch(r"\s*\\begin\{(equation\*?|displaymath)\}\s*(.*?)\s*\\end\{\1\}\s*",raw,re.S)
            require(m is not None,"formula must be a complete supported source environment")
            latex=re.sub(r"\\label\{[^{}]+\}","",m.group(2)).strip()
            require(0<len(latex)<=16000,"invalid formula length")
            item["latex"]=latex
        else:
            asset=by_id.get(e.get("asset"))
            require(asset is not None and asset["role"] in ("figure","graph") and asset["media_type"] in ("image/png","image/jpeg","image/webp"),"reviewed visual asset required")
            if asset.get("provenance",{}).get("kind")=="visual":
                require(asset["provenance"]["source"]==e["source"] and asset["provenance"]["material_kind"]==kind,"visual source does not match element")
            item["asset_sha256"]=asset["sha256"]
        ids.add(identifier);elements.append(item)
    manifest={"schema_version":1,"book_id":book,"version":version,"source_commit":source,"pdf_sha256":pdf_hash,"pages":pages,"elements":sorted(elements,key=lambda e:(e["page"],e["rect"][1],e["id"])),"assets":sorted(assets,key=lambda a:a["id"])}
    if mapping.get("reading_pages"):
        manifest["reading_pages"]=reading_pages(repo,source,book,files,mapping,elements,pages)
    if qa_only:manifest["qa_only"]=True
    raw=canonical(manifest);require(len(raw)<=MAX_MANIFEST,"manifest too large")
    (out/"manifest.json").write_bytes(raw)
    # Full source is a separate editorial archive, never included in learner manifest.
    with (out/"editorial-source.tar").open("wb") as stream:
        subprocess.run(["git","-C",str(repo),"archive","--format=tar",source,"books/"+book],stdout=stream,check=True,timeout=180)
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("repo","book","version","pdf","receipt","mapping","out"):p.add_argument("--"+k,required=True)
    p.add_argument("--review-dir",type=Path)
    a=p.parse_args()
    m=build(Path(a.repo),a.book,a.version,Path(a.pdf),json.loads(Path(a.receipt).read_text()),json.loads(Path(a.mapping).read_text()),Path(a.out),a.review_dir)
    print(json.dumps({"book":m["book_id"],"source":m["source_commit"],"pdf_sha256":m["pdf_sha256"],"elements":len(m["elements"]),"assets":len(m["assets"])},ensure_ascii=False))
if __name__=="__main__":main()
