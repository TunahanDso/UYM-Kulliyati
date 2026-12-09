"""Normalize editorial plan and actual TeX inputs for a preview candidate.
No credentials, no network, no source modification. Requires PyYAML for YAML plans.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import yaml

BOOKS = {
 "UYM-004": ("Modern Gömülü Sistem Mimarisi", "chapters/manifest.yml", 30),
 "UYM-005": ("Güç Elektroniği, Elektrik Makineleri ve Hareket Sistemleri", "PLAN.md", 32),
 "UYM-006": ("Modern Robotik: Kinematik, Dinamik ve Hareket", "chapters/manifest.yml", 31),
 "UYM-007": ("Algılama, Sensör Füzyonu ve Makine Görüsü", "book-plan.md", 38),
}
def normalize_status(s):
    s = str(s).strip().casefold().replace("\u0307","")
    if s == "planned" or s == "planlandı": return "planned"
    if s == "draft" or s.startswith(("taslak", "ilk taslak")): return "draft"
    raise ValueError("unknown editorial status: "+s)

def plan(book, folder):
    title, path, total = BOOKS[book]
    raw = (folder/path).read_text(encoding="utf-8")
    if path.endswith(".yml"):
        d=yaml.safe_load(raw)
        if d["book"]!=book: raise ValueError("wrong book manifest")
        rows=[(int(x["number"]),str(x["title"]),normalize_status(x["status"])) for x in d["chapters"]]
    else:
        rows=[]
        for line in raw.splitlines():
            if not line.startswith("|"): continue
            cells=[x.strip() for x in line.strip("|").split("|")]
            i=0 if book=="UYM-005" else 1
            if len(cells)==i+3 and cells[i].isdigit():
                rows.append((int(cells[i]),cells[i+1],normalize_status(cells[i+2])))
    if len(rows)!=total or [x[0] for x in rows]!=list(range(1,total+1)):
        raise ValueError("editorial plan is incomplete or not consecutive")
    if any(not t.strip() or len(t)>300 for _,t,_ in rows): raise ValueError("invalid title")
    return title, rows

def inspect(book, folder):
    title, rows=plan(book,folder)
    tex=(folder/"main.tex").read_text(encoding="utf-8")
    # Strip ordinary comments before extracting explicit chapter includes.
    tex="\n".join(re.split(r"(?<!\\)%",line,maxsplit=1)[0] for line in tex.splitlines())
    includes=re.findall(r"\\(?:input|include)\{(chapters/(\d{2})-[A-Za-z0-9_-]+)(?:\.tex)?\}",tex)
    nums=[int(n) for _,n in includes]
    if not nums or len(set(nums))!=len(nums) or nums!=list(range(1,len(nums)+1)):
        raise ValueError("included chapters must be a consecutive nonempty prefix")
    if any(n>len(rows) for n in nums): raise ValueError("unknown chapter")
    for rel,n in includes:
        p=folder/(rel+".tex")
        if not p.is_file() or p.is_symlink(): raise ValueError("missing chapter source: "+rel)
        raw=p.read_text(encoding="utf-8")
        # Some books organize chapters as short wrappers around substantial section files.
        if len(raw.encode("utf-8"))<300:
            sub=re.findall(r"\\input\{(chapters/ch\d{2}/[A-Za-z0-9_-]+)\}",raw)
            if not sub: raise ValueError("empty chapter source: "+rel)
            total=0
            for name in sub:
                child=folder/(name+".tex")
                if not child.is_file() or child.is_symlink(): raise ValueError("missing section: "+name)
                total+=child.stat().st_size
            if total<300: raise ValueError("empty chapter sections: "+rel)
        if rows[int(n)-1][2]!="draft": raise ValueError("included chapter is still planned: "+n)
    drafts=[n for n,_,s in rows if s=="draft"]
    # A written source file is not an editorial acceptance or a published chapter.
    return {"schema_version":1,"book_id":book,"title":title,"edition":"preview",
        "total_chapters":len(rows),"draft_chapters":len(drafts),"included_chapters":len(nums),
        "chapters":[{"number":n,"title":t,"status":s,"included":n in nums} for n,t,s in rows]}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--book",choices=BOOKS,required=True)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--pdf",type=Path)
    a=p.parse_args()
    root=a.source.resolve()
    meta=inspect(a.book,root/"books"/a.book)
    commit=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
    if not re.fullmatch("[a-f0-9]{40}",commit): raise ValueError("invalid source identity")
    meta["source_commit"]=commit
    if a.pdf:
        if a.pdf.stat().st_size>100*1024*1024: raise ValueError("preview exceeds 100 MiB")
        subprocess.run(["qpdf","--check",str(a.pdf)],check=True)
        pages=int(subprocess.check_output(["qpdf","--show-npages",str(a.pdf)]))
        if pages<meta["included_chapters"]: raise ValueError("invalid PDF page count")
        meta["artifact"]={"sha256":hashlib.sha256(a.pdf.read_bytes()).hexdigest(),"bytes":a.pdf.stat().st_size,"pages":pages}
    a.output.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"{a.book}: {meta['draft_chapters']}/{meta['total_chapters']} drafts; {meta['included_chapters']} in PDF; source {commit}")
if __name__=="__main__": main()
