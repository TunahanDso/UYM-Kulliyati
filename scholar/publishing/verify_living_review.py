"""Bind unprivileged Living Book review outputs to the independently verified PDF.
No TeX execution, archive extraction to disk, credentials, or automatic approval.
"""
import argparse
import json
import math
from pathlib import Path
import re
import zipfile
from build_living_package import BOOK, COMMIT, SHA, digest, git, require, source_slice, tracked, read_source, rect_ok

from generated_living_data import allowed,MAX_DATA,MAX_TOTAL

LIMIT=128*1024*1024
MAX_JSON=8*1024*1024
VISUAL=re.compile(r"visuals/visual-[a-f0-9]{24}\.(?:png|pdf)")
GENERATED=re.compile(r"generated-data/[a-f0-9]{64}\.csv")
def check_archive(path,selected,limit):
    require(path.is_file() and 0<path.stat().st_size<=limit,"invalid archive size")
    require("sha256:"+digest(path.read_bytes())==selected["digest"],"archive hash mismatch")

def json_member(z,name,limit=MAX_JSON):
    info=z.getinfo(name)
    require(0<info.file_size<=limit,"JSON member size")
    return json.loads(z.read(info))

def verify(repo,book,source,selected,directory):
    require(BOOK.fullmatch(book) and COMMIT.fullmatch(source),"invalid identity")
    require(git(repo,"rev-parse","HEAD").decode().strip()==source,"wrong checkout")
    p=directory/"verification.zip"
    check_archive(p,selected["verification"],65536)
    with zipfile.ZipFile(p) as z:
        require(z.namelist()==["verification.json"],"unexpected verification archive")
        receipt=json_member(z,"verification.json",65536)
    require(receipt["book"]==book and receipt["source"]==source,"wrong PDF receipt")
    if receipt["state"]=="verified_plan":
        require(selected.get("living") is None,"plan cannot have Living Book content")
        return {"book":book,"source":source,"state":"plan_only"}
    require(receipt["state"]=="verified_candidate","invalid PDF receipt")
    require(selected.get("living") is not None,"Living Book sidecar missing")
    p=directory/"living.zip"
    check_archive(p,selected["living"],LIMIT)
    files=tracked(repo,source,book);sha=receipt["artifact"]["sha256"];pages=receipt["pages"]
    with zipfile.ZipFile(p) as z:
        seen=set();total=0
        for i in z.infolist():
            name=i.filename
            require(name not in seen and not i.is_dir(),"duplicate/directory member")
            require(name in ("living-review.json","visuals/visual-review.json") or VISUAL.fullmatch(name) or GENERATED.fullmatch(name),"unexpected member "+name)
            require(0<i.file_size<=16*1024*1024,"member exceeds limit")
            total+=i.file_size;require(total<=LIMIT,"uncompressed sidecar exceeds limit")
            seen.add(name)
        def identity(d):
            require(d["schema_version"]==1 and d["state"]=="review_required" and d["book_id"]==book and d["source_commit"]==source and d["pdf_sha256"]==sha,"review release differs from verified PDF")
        report=json_member(z,"living-review.json");identity(report)
        require(report["pages"]==pages,"wrong page count")
        elements=report["elements"];ids=set()
        require(len(elements)<=20000,"too many elements")
        for e in elements:
            require(e["id"] not in ids and e["kind"]=="formula" and type(e["page"]) is int and 1<=e["page"]<=pages and rect_ok(e["rect"]),"invalid formula candidate")
            ids.add(e["id"]);raw=source_slice(repo,source,book,files,e["source"])
            require(re.fullmatch(r"\s*\\begin\{equation\}.*\\end\{equation\}\s*",raw,re.S) is not None,"not a complete equation")
        for a in report["asset_candidates"]:
            data=read_source(repo,source,book,files,a["path"])
            require(len(data)==a["bytes"] and digest(data)==a["sha256"],"source asset differs")
        visuals=json_member(z,"visuals/visual-review.json");identity(visuals)
        expected={"living-review.json","visuals/visual-review.json"}
        generated_paths=set();generated_total=0
        for a in report.get("generated_data",[]):
            rel=a["path"];sha_data=a["sha256"]
            require(allowed(rel) and rel not in generated_paths and SHA.fullmatch(sha_data) and a["media_type"]=="text/csv" and a["review"]=="required","invalid generated data")
            generated_paths.add(rel)
            require(type(a["bytes"]) is int and 0<a["bytes"]<=MAX_DATA,"invalid generated size")
            previous=digest(read_source(repo,source,book,files,rel)) if rel in files else None
            require(previous==a["source_sha256"] and previous!=sha_data,"generated source provenance mismatch")
            name="generated-data/"+sha_data+".csv"
            raw=z.read(name)
            require(len(raw)==a["bytes"] and digest(raw)==sha_data,"generated data hash mismatch")
            generated_total+=len(raw);require(generated_total<=MAX_TOTAL,"generated data exceeds limit")
            expected.add(name)
        require(not generated_paths.intersection(a["path"] for a in report["asset_candidates"]),"generated data appears as original source")

        for v in visuals["items"]:
            require(v["kind"] in ("box","figure") and v["review"]=="required","invalid visual type")
            source_slice(repo,source,book,files,v["source"])
            require(len(v["assets"])==2,"visual master and preview required")
            media=set()
            for a in v["assets"]:
                name="visuals/"+a["file"]
                require(VISUAL.fullmatch(name) and name not in expected,"invalid or duplicate visual")
                raw=z.read(name);expected.add(name)
                require(len(raw)==a["bytes"] and digest(raw)==a["sha256"],"visual asset mismatch")
                typ=a["media_type"];media.add(typ)
                require((typ=="application/pdf" and name.endswith(".pdf") and raw.startswith(b"%PDF-")) or (typ=="image/png" and name.endswith(".png") and raw.startswith(b"\x89PNG\r\n\x1a\n")),"visual signature mismatch")
            require(media=={"application/pdf","image/png"},"visual asset types")
        require(expected==seen,"unreferenced review members")
        require(elements or visuals["items"],"empty review output")
    return {"state":"verified_review_only","book":book,"source":source,"pdf_sha256":sha,"pdf_verification_digest":selected["verification"]["digest"],"living_archive_digest":selected["living"]["digest"],"living_artifact_id":selected["living"]["id"],"formula_candidates":len(elements),"visual_samples":len(visuals["items"]),"source_assets":len(report["asset_candidates"]),"generated_data":len(report.get("generated_data",[])),"approval":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("repo","book","source","selected","directory","out"):p.add_argument("--"+k,required=True)
    a=p.parse_args()
    result=verify(Path(a.repo),a.book,a.source,json.loads(Path(a.selected).read_text()),Path(a.directory))
    Path(a.out).write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()
