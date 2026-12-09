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

BOOK_ID = re.compile(r"UYM-(?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2})")
def normalize_status(s):
    s = str(s).strip().casefold().replace("\u0307","")
    if s in ("planned","planlandı"): return "planned"
    if s in ("draft","done") or s.startswith(("taslak","ilk taslak")): return "draft"
    raise ValueError("unknown editorial status: "+s)

def read_source(folder, name, limit=262144):
    p=folder/name
    if p.is_symlink() or not p.is_file() or p.stat().st_size>limit:
        raise ValueError("missing or invalid source: "+name)
    if not p.resolve().is_relative_to(folder.resolve()):
        raise ValueError("source outside book")
    return p.read_text(encoding="utf-8")

def plan(book, folder):
    if not BOOK_ID.fullmatch(book): raise ValueError("invalid book ID")
    # New projects declare a standard manifest. Legacy books are discovered by
    # existing YAML or Markdown plan shape, not a book-specific registry.
    config=folder/"publication.json"
    if config.exists():
        d=json.loads(read_source(folder,"publication.json"))
        if set(d)!={"schema_version","book_id","title","chapters"} or d["schema_version"]!=1 or d["book_id"]!=book:
            raise ValueError("invalid publication manifest")
        title=d["title"]
        rows=[(x["number"],x["title"],normalize_status(x["status"])) for x in d["chapters"] if set(x)=={"number","title","status"}]
        if len(rows)!=len(d["chapters"]): raise ValueError("invalid chapter fields")
    else:
        readme=read_source(folder,"README.md")
        m=re.search(r"^# "+re.escape(book)+r"\s+[—–-]\s+(.+)$",readme,re.M)
        if not m: raise ValueError("missing canonical README title")
        title=m.group(1).strip()
        if (folder/"chapters/manifest.yml").exists():
            d=yaml.safe_load(read_source(folder,"chapters/manifest.yml"))
            if d["book"]!=book: raise ValueError("wrong book manifest")
            rows=[(int(x["number"]),x["title"],normalize_status(x["status"])) for x in d["chapters"]]
        else:
            candidates=[name for name in ("PLAN.md","book-plan.md") if (folder/name).exists()]
            if len(candidates)!=1: raise ValueError("missing or ambiguous chapter plan")
            rows=[]
            plan_text=read_source(folder,candidates[0])
            for line in plan_text.splitlines():
                if not line.startswith("|"): continue
                cells=[x.strip() for x in line.strip("|").split("|")]
                if len(cells)==3 and cells[0].isdigit(): i=0
                elif len(cells)==4 and cells[1].isdigit(): i=1
                else: continue
                rows.append((int(cells[i]),cells[i+1],normalize_status(cells[i+2])))
            if not rows:
                # Numbered legacy plans have no status column. Only actual included source may count as draft.
                tex=read_source(folder,"main.tex")
                tex="\n".join(re.split(r"(?<!\\)%",line,maxsplit=1)[0] for line in tex.splitlines())
                included={int(n) for n in re.findall(r"\\(?:input|include)\{chapters/(\d{2})-[A-Za-z0-9_-]+(?:\.tex)?\}",tex)}
                rows=[(int(n),t.strip(),"draft" if int(n) in included else "planned") for n,t in re.findall(r"^(\d+)\.\s+(.+)$",plan_text,re.M)]
    if not isinstance(title,str) or not 1<=len(title.strip())<=270: raise ValueError("invalid book title")
    if not 1<=len(rows)<=100 or any(type(n) is not int or n!=i or not isinstance(t,str) or not 1<=len(t.strip())<=300 for i,(n,t,s) in enumerate(rows,1)):
        raise ValueError("editorial plan is incomplete or not consecutive")
    return title.strip(), rows

def inspect(book, folder):
    title, rows=plan(book,folder)
    tex=read_source(folder,"main.tex")
    # Strip ordinary comments before extracting explicit chapter includes.
    tex="\n".join(re.split(r"(?<!\\)%",line,maxsplit=1)[0] for line in tex.splitlines())
    includes=re.findall(r"\\(?:input|include)\{(chapters/(\d{2})-[A-Za-z0-9_-]+)(?:\.tex)?\}",tex)
    nums=[int(n) for _,n in includes]
    if len(set(nums))!=len(nums) or nums!=list(range(1,len(nums)+1)):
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
    p.add_argument("--book",required=True)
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
        if not meta["included_chapters"] or pages<meta["included_chapters"]: raise ValueError("invalid PDF page count")
        meta["artifact"]={"sha256":hashlib.sha256(a.pdf.read_bytes()).hexdigest(),"bytes":a.pdf.stat().st_size,"pages":pages}
    a.output.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"{a.book}: {meta['draft_chapters']}/{meta['total_chapters']} drafts; {meta['included_chapters']} in PDF; source {commit}")
if __name__=="__main__": main()
