#!/usr/bin/env python3
"""UYM-006 reproducible release preflight. Run from any directory.
Never overwrites the checkout's CSV/PDF sources. Uses a clean temporary copy.
Exit nonzero for failed/missing checks; a machine PASS is not editorial approval.
Requires Python 3.10+, Node.js, latexmk, pdflatex and biber for full run.
"""
import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BOOK = Path(__file__).resolve().parents[1]
REPO = BOOK.parents[1]
TITLE_BOXES = set("definition principle intuition warning field derivation workedexample validity dimension wrongmodel".split())
PLAIN_BOXES = {"chaptergoal", "assumption", "uym"}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return path.read_text(encoding="utf-8")

def preflight(book):
    main = read(book / "main.tex")
    manifest = read(book / "chapters/manifest.yml")
    chapter_inputs = re.findall(r"\\input\{(chapters/[^}]+)\}", main)
    expected = list(range(1, 32))
    errors = []
    if [int(Path(p).name[:2]) for p in chapter_inputs] != expected:
        errors.append("main.tex chapter numbers/order")
    if [int(n) for n in re.findall(r"(?m)^\s*-\s*number:\s*(\d+)",manifest)] != expected:
        errors.append("manifest chapter numbers/order")
    tex_files = sorted(book.rglob("*.tex"))
    keys = set(re.findall(r"@\w+\s*\{\s*([^,\s]+)",read(book/"references.bib")))
    labels, refs = {}, []
    for file in tex_files:
        s = read(file)
        rel = str(file.relative_to(book))
        stack = []
        for m in re.finditer(r"\\(begin|end)\{([^}]+)\}",s):
            action, env = m.groups()
            if action == "begin":
                stack.append(env)
                if env.endswith("box") and env[:-3] in TITLE_BOXES and not re.match(r"\s*\{",s[m.end():]):
                    errors.append(f"{rel}: missing title in {env}")
            elif not stack or stack.pop() != env:
                errors.append(f"{rel}: mismatched {env}")
        if stack:
            errors.append(f"{rel}: unclosed {stack}")
        for target in re.findall(r"\\input\{([^}]+)\}",s):
            p = book / target
            if not p.suffix:
                p = p.with_suffix(".tex")
            if not p.is_file():
                errors.append(f"{rel}: missing input {target}")
        for target in re.findall(r"\{(simulations/data/[^}]+\.csv)\}",s):
            if not (book/target).is_file():
                errors.append(f"{rel}: missing CSV {target}")
        for group in re.findall(r"\\(?:cite|parencite|textcite)\{([^}]+)\}",s):
            for key in group.split(","):
                if key.strip() not in keys:
                    errors.append(f"{rel}: unknown citation {key}")
        for label in re.findall(r"\\label\{([^}]+)\}",s):
            if label in labels:
                errors.append(f"{rel}: duplicate label {label} (also {labels[label]})")
            labels[label] = rel
        for group in re.findall(r"\\(?:ref|eqref|pageref|cref|Cref)\{([^}]+)\}",s):
            refs.extend((rel,key.strip()) for key in group.split(","))
    for rel,label in refs:
        if label not in labels:
            errors.append(f"{rel}: unresolved label {label}")
    for ch in chapter_inputs:
        f = book/(ch+".tex")
        if f.is_file() and len(re.findall(r"\\chapter\{",read(f))) != 1:
            errors.append(f"{ch}: expected exactly one chapter")
    return {"chapters":len(chapter_inputs),"tex_files":len(tex_files),"bibliography_keys":len(keys),"labels":len(labels),"errors":errors}

def compare_csv(old,new):
    # Finite numeric values compared with documented tolerance. All other cells exact.
    with old.open(encoding="utf-8",newline="") as a, new.open(encoding="utf-8",newline="") as b:
        x,y=list(csv.reader(a)),list(csv.reader(b))
    if len(x)!=len(y) or not x or x[0]!=y[0]:
        return "header or row count mismatch"
    for i,(a,b) in enumerate(zip(x[1:],y[1:]),2):
        if len(a)!=len(b):
            return f"row {i}: width mismatch"
        for j,(u,v) in enumerate(zip(a,b),1):
            if u==v:
                continue
            try:
                a_num,b_num=float(u),float(v)
                ok=math.isfinite(a_num) and math.isfinite(b_num) and math.isclose(a_num,b_num,rel_tol=1e-9,abs_tol=1e-10)
            except ValueError:
                ok=False
            if not ok:
                return f"row {i}, col {j}: {u!r} != {v!r}"
    return None

def run(cmd,cwd,log):
    try:
        p=subprocess.run(cmd,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",timeout=600)
        log.write_text(p.stdout,encoding="utf-8")
        return p.returncode
    except (OSError,subprocess.TimeoutExpired) as e:
        log.write_text(str(e),encoding="utf-8")
        return 125

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path,required=True,help="new or empty directory for evidence, logs and draft PDF")
    ap.add_argument("--skip-tex",action="store_true",help="numerical and static checks only; never a full release pass")
    args=ap.parse_args()
    out=args.out.resolve()
    if out.exists() and any(out.iterdir()):
        ap.error("--out must be new or empty")
    out.mkdir(parents=True,exist_ok=True)
    report={"static":preflight(BOOK),"experiments":[],"csv_errors":[],"tex":"NOT_RUN","editorial_acceptance":"NOT_PERFORMED"}
    with tempfile.TemporaryDirectory(prefix="uym006-") as tmp:
        root=Path(tmp)
        book=root/"books/UYM-006"
        shutil.copytree(BOOK,book,ignore=shutil.ignore_patterns("*.aux","*.log","*.bbl","*.bcf","*.blg","*.fls","*.fdb_latexmk","*.pdf","__pycache__"))
        shutil.copytree(REPO/"shared",root/"shared")
        data=book/"simulations/data"
        originals={f.name:f for f in (BOOK/"simulations/data").glob("*.csv")}
        for f in data.glob("*.csv"):
            f.unlink()
        scripts=sorted((book/"simulations/python").glob("ch*.py"))+sorted((book/"simulations/javascript").glob("ch*.cjs"))
        for f in scripts:
            cmd=[sys.executable,str(f)] if f.suffix==".py" else ["node",str(f)]
            code=run(cmd,book,out/(f.stem+".log"))
            report["experiments"].append({"file":f.name,"returncode":code,"source_sha256":sha(f)})
        generated={f.name:f for f in data.glob("*.csv")}
        for name in sorted(originals.keys()|generated.keys()):
            if name not in originals or name not in generated:
                report["csv_errors"].append(f"{name}: missing baseline or output")
                continue
            error=compare_csv(originals[name],generated[name])
            if error:
                report["csv_errors"].append(f"{name}: {error}")
        report["csv_count"]=len(generated)
        if not args.skip_tex:
            code=run(["latexmk","-pdf","-halt-on-error","-interaction=nonstopmode","-file-line-error","main.tex"],book,out/"latexmk.log")
            pdf=book/"main.pdf"
            log=book/"main.log"
            if log.is_file():
                shutil.copy2(log,out/"main.log")
                logtext=read(log)
                report["tex_warnings"]=[l for l in logtext.splitlines() if re.search(r"Overfull|Underfull|undefined|Warning:",l,re.I)]
            if code==0 and pdf.is_file():
                dest=out/"UYM-006-review.pdf"
                shutil.copy2(pdf,dest)
                report["tex"]="BUILT_DRAFT"
                report["pdf_sha256"]=sha(dest)
                report["page_count"]="inspect PDF with pdfinfo"
                if shutil.which("pdfinfo"):
                    run(["pdfinfo",str(dest)],book,out/"pdfinfo.txt")
                    match=re.search(r"(?m)^Pages:\s*(\d+)",read(out/"pdfinfo.txt"))
                    if match:
                        report["page_count"]=int(match[1])
            else:
                report["tex"]="FAILED"
    numbers=[int(x["file"][2:4]) for x in report["experiments"]]
    unresolved=any(re.search(r"undefined|Overfull",w,re.I) for w in report.get("tex_warnings",[]))
    ok=(not report["static"]["errors"] and sorted(numbers)==list(range(1,32))
        and all(x["returncode"]==0 for x in report["experiments"]) and not report["csv_errors"]
        and report["tex"]=="BUILT_DRAFT" and not unresolved)
    report["machine_gate"]="PASS" if ok else "OPEN"
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k not in ("experiments","tex_warnings")},ensure_ascii=False,indent=2))
    return 0 if ok else 1

if __name__=="__main__":
    sys.exit(main())
