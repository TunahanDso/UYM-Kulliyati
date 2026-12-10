"""Render a small, source-derived visual review set in unprivileged CI.

Uses original book preamble, exact source digest and TeX itself. No PDF guessing,
no execution of student code, no publication, no silent replacement of a figure.
Standalone output is explicitly review-only; counters/references may differ.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from build_living_package import BOOK, COMMIT, digest, git, require, source_slice, tracked, read_source
from discover_living_materials import discover
from generated_living_data import capture

def visual_tex(preamble,raw,kind):
    require(len(preamble)<=300000,"preamble too large")
    require(not re.search(r"\\(?:usepackage|RequirePackage)(?:\[[^]]*\])?\{[^}]*\bpreview\b",preamble),"preview already configured")
    if kind=="figure":
        # One complete TikZ object only; not a caption, and not partial source.
        pictures=re.findall(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}",raw,re.S)
        require(len(pictures)==1 and raw.count(r"\begin{tikzpicture}")==1 and raw.count(r"\end{tikzpicture}")==1,"figure is not one complete TikZ object")
        body=r"\centering"+"\n"+pictures[0]
    elif kind=="box":
        require(re.match(r"\s*\\begin\{(?:definition|principle|intuition|warning|field|example|worked|solution|uym)box\}",raw),"unsupported box")
        body=raw
    else:raise ValueError("unsupported visual kind")
    # Keep the original preamble, typography, TikZ styles and box definitions.
    return preamble+"\n"+r"\usepackage[active,tightpage]{preview}"+"\n"+r"\setlength{\PreviewBorder}{4pt}"+"\n"+r"\begin{document}"+"\n"+r"\begin{preview}"+"\n"+r"\begin{minipage}{\textwidth}"+"\n"+body+"\n"+r"\end{minipage}"+"\n"+r"\end{preview}"+"\n"+r"\end{document}"+"\n"

def render(repo,book,commit,report,out,limit=6):
    require(BOOK.fullmatch(book) and COMMIT.fullmatch(commit),"invalid identity")
    require(git(repo,"rev-parse","HEAD").decode().strip()==commit,"checkout differs")
    require(capture(repo,book,commit)==report.get("generated_data",[]),"generated data changed since full book build")
    require(report.get("source_commit")==commit and report.get("book_id")==book and report.get("state")=="review_required","review report identity mismatch")
    bookdir=(repo/"books"/book).resolve()
    pdf=bookdir/"main.pdf"
    require(pdf.is_file() and digest(pdf.read_bytes())==report.get("pdf_sha256"),"full book PDF differs from review report")
    files=tracked(repo,commit,book)
    source=read_source(repo,commit,book,files,"main.tex").decode("utf-8")
    require(source.count(r"\begin{document}")==1,"unsupported document preamble")
    preamble=source.split(r"\begin{document}",1)[0]
    found=[c for c in discover(repo,book,commit)["candidates"] if c["kind"] in ("figure","box")]
    # Prefer the actual layered architecture figure for the pilot, then balance types.
    chosen=[]
    for c in found:
        if c["kind"]=="figure" and "fig:layered-architecture" in source_slice(repo,commit,book,files,c["source"]):
            chosen.append(c);break
    for kind in ("box","figure"):
        for c in found:
            if c["kind"]==kind and c not in chosen:
                chosen.append(c)
                if sum(x["kind"]==kind for x in chosen)>=max(1,limit//2):break
    out.mkdir(parents=True,exist_ok=False)
    items=[];failures=[]
    for c in chosen[:limit]:
        ref=c["source"];identifier="visual-"+digest((ref["file"]+":"+str(ref["start"])+":"+ref["sha256"]).encode())[:24]
        try:
            raw=source_slice(repo,commit,book,files,ref)
            tex=visual_tex(preamble,raw,c["kind"])
            with tempfile.TemporaryDirectory(prefix="uym-visual-") as tmp:
                tmp=Path(tmp);entry=tmp/"visual.tex";entry.write_text(tex,encoding="utf-8")
                # Build from the original book working directory for relative inputs/assets.
                for _ in range(2):
                    result=subprocess.run(["pdflatex","-no-shell-escape","-interaction=nonstopmode","-halt-on-error","-file-line-error","-output-directory="+str(tmp),str(entry)],cwd=bookdir,capture_output=True,timeout=75)
                    if result.returncode:raise ValueError("TeX fragment compilation failed: "+result.stdout.decode(errors="replace")[-700:])
                produced=tmp/"visual.pdf"
                info=subprocess.check_output(["pdfinfo",str(produced)],timeout=15,env={**os.environ,"LC_ALL":"C"}).decode(errors="replace")
                require(re.search(r"^Pages:\s+1\s*$",info,re.M),"visual is not a single page")
                # Preserve vector PDF master AND a bounded raster preview for the reader.
                subprocess.run(["pdftoppm","-f","1","-l","1","-scale-to","1800","-singlefile","-png",str(produced),str(tmp/"preview")],check=True,timeout=30,capture_output=True)
                assets=[]
                for file,ext,media in [(produced,"pdf","application/pdf"),(tmp/"preview.png","png","image/png")]:
                    data=file.read_bytes()
                    require(0<len(data)<=16*1024*1024,"visual exceeds size limit")
                    name=identifier+"."+ext;(out/name).write_bytes(data)
                    assets.append({"file":name,"media_type":media,"bytes":len(data),"sha256":digest(data)})
            title=c["context_candidate"]
            if c["kind"]=="box":
                match=re.match(r"\s*\\begin\{[^}]+\}\{([^{}\n]+)\}",raw)
                title=match.group(1) if match else c["environment"]
            items.append({"id":identifier,"kind":c["kind"],"title":title,"source":ref,"assets":assets,"review":"required","method":"original-preamble-fragment-tex"})
        except (ValueError,OSError,subprocess.SubprocessError) as e:
            failures.append({"id":identifier,"source":ref,"reason":str(e)[:900]})
    result={"schema_version":1,"state":"review_required","book_id":book,"source_commit":commit,"pdf_sha256":report["pdf_sha256"],"items":items,"failures":failures,"visual_candidates":len(found),"attempted":len(chosen[:limit])}
    (out/"visual-review.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"visual_candidates":len(found),"rendered":len(items),"failed":len(failures)},ensure_ascii=False))
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("repo","book","source","report","out"):p.add_argument("--"+k,required=True)
    p.add_argument("--limit",type=int,default=6)
    a=p.parse_args();require(2<=a.limit<=12,"invalid limit")
    render(Path(a.repo).resolve(),a.book,a.source,json.loads(Path(a.report).read_text()),Path(a.out),a.limit)
if __name__=="__main__":main()
