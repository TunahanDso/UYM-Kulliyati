"""Exercise the package builder with real independently verified CI artifacts.
No editorial approval is manufactured. The QA package is temporary, marked QA-only,
and is never exported or staged. Only numerical diagnostics are retained.
"""
import argparse
import json
from pathlib import Path
import tempfile
import zipfile
from build_living_package import build,digest,require,canonical
from prepare_living_review import load,worksheet
from verify_candidate_archive import verify as verify_pdf
from verify_living_review import check_archive,json_member

def run(repo,book,source,directory,version,expected):
    directory=Path(directory)
    selection=json.loads((directory/"selected.json").read_text())
    require(selection==expected,"artifact selection differs from pinned CI artifacts")
    check_archive(directory/"preview.zip",selection["preview"],40*1024*1024)
    result,report,visuals=load(repo,book,source,directory)
    require(result["state"]=="verified_review_only","real review required")
    verified=verify_pdf(directory/"preview.zip",selection["preview"]["digest"],book,source,version,repo/"books"/book)
    with zipfile.ZipFile(directory/"verification.zip") as z:
        receipt=json_member(z,"verification.json",65536)
    require(all(receipt.get(k)==v for k,v in verified.items()),"fresh PDF verification differs")
    require(receipt["candidate_id"]==selection["preview"]["id"] and receipt["candidate_digest"]==selection["preview"]["digest"],"PDF receipt names another artifact")
    w=worksheet(result,report,visuals)
    # Exercise all verified formula and source/data assets. Visual PNG and PDF
    # assets are included independently, without inventing a page rectangle.
    assets=[{k:v for k,v in a.items() if k!="bytes"} for a in w["assets"]]
    for v in w["visuals"]:
        for a in v["assets"]:
            suffix=Path(a["file"]).suffix[1:]
            assets.append({"id":"qa-"+v["id"]+"-"+suffix,"role":"figure","origin":"verified_build","build_kind":"visual","path":"visuals/"+a["file"],"sha256":a["sha256"]})
    m={**{k:w[k] for k in ("schema_version","book_id","source_commit","pdf_sha256","review_archive_digest")},"state":"qa_only","elements":w["formulas"],"assets":assets}
    require(m["elements"] and m["assets"],"empty real package QA")
    with tempfile.TemporaryDirectory(prefix="living-package-qa-") as tmp:
        tmp=Path(tmp)
        with zipfile.ZipFile(directory/"preview.zip") as z:
            pdf=tmp/"book.pdf";pdf.write_bytes(z.read("book.pdf"))
        out=tmp/"package"
        pack=build(repo,book,version,pdf,receipt,m,out,directory,qa_only=True)
        require(pack.get("qa_only") is True,"missing QA boundary")
        require(pack["pdf_sha256"]==digest(pdf.read_bytes()),"PDF identity")
        require(len(pack["elements"])==len(w["formulas"]) and len(pack["assets"])==len(assets),"package coverage differs")
        seen=set()
        for a in pack["assets"]:
            blob=out/"blobs"/a["sha256"]
            data=blob.read_bytes()
            require(len(data)==a["bytes"] and digest(data)==a["sha256"],"packaged blob invalid")
            seen.add(a["sha256"])
        require({p.name for p in (out/"blobs").iterdir()}==seen,"unreferenced package blob")
        require((out/"editorial-source.tar").is_file(),"missing editorial archive")
        # A second invocation proves normal builder cannot accept a QA mapping.
        try:build(repo,book,version,pdf,receipt,m,tmp/"forbidden",directory)
        except ValueError as exc:require("approved mapping" in str(exc),"unexpected approval rejection")
        else:raise ValueError("QA mapping accepted for publication")
        # Only the aggregate result is returned; no learner manifest/blobs leave tmp.
        return {"state":"qa_passed_not_publishable","book":book,"source_commit":source,"pdf_sha256":pack["pdf_sha256"],"pages":pack["pages"],"formulas":len(pack["elements"]),"assets":len(pack["assets"]),"generated_data":sum(a.get("provenance",{}).get("kind")=="generated_data" for a in pack["assets"]),"standalone_visual_assets":sum(a.get("provenance",{}).get("kind")=="visual" for a in pack["assets"]),"unique_blobs":len(seen),"blob_bytes":sum((out/"blobs"/h).stat().st_size for h in seen),"manifest_bytes":len(canonical(pack)),"approval":False,"uploaded":False}
def main():
    p=argparse.ArgumentParser()
    for k in ("repo","book","source","directory","version","expected","out"):p.add_argument("--"+k,required=True)
    a=p.parse_args()
    result=run(Path(a.repo),a.book,a.source,Path(a.directory),a.version,json.loads(Path(a.expected).read_text()))
    Path(a.out).write_bytes(canonical(result))
    print(json.dumps(result,ensure_ascii=False))
if __name__=="__main__":main()
