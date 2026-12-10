"""Assemble a release candidate from explicitly reviewed CI artifacts.

The normal production-format builder is used, not its QA-only mode.
No upload to storage, activation, or reviewer authentication occurs here.
An independently authorized staging job remains mandatory.
"""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import zipfile
from build_living_package import build,canonical,digest,require,BOOK,COMMIT,VERSION
from prepare_living_review import load,worksheet,compile_decisions
from verify_candidate_archive import verify as verify_pdf
from verify_living_review import check_archive,json_member

def assemble(repo,book,source,version,directory,decisions,out,*,verification_version=None):
    require(BOOK.fullmatch(book) and COMMIT.fullmatch(source) and VERSION.fullmatch(version),"invalid identity")
    directory=Path(directory);out=Path(out)
    selection=json.loads((directory/"selected.json").read_text())
    require(set(selection)=={"preview","verification","living"},"invalid artifact selection")
    preview=directory/"preview.zip"
    check_archive(preview,selection["preview"],40*1024*1024)
    result,report,visuals=load(repo,book,source,directory)
    require(result["state"]=="verified_review_only","verified content required")
    w=worksheet(result,report,visuals)
    mapping=compile_decisions(w,decisions)
    fresh=verify_pdf(preview,selection["preview"]["digest"],book,source,verification_version or version,repo/"books"/book)
    with zipfile.ZipFile(directory/"verification.zip") as z:
        receipt=json_member(z,"verification.json",65536)
    require(receipt["state"]=="verified_candidate" and all(receipt.get(k)==v for k,v in fresh.items()),"fresh PDF verification differs")
    require(receipt["candidate_id"]==selection["preview"]["id"] and receipt["candidate_digest"]==selection["preview"]["digest"],"wrong PDF artifact")
    with tempfile.TemporaryDirectory(prefix="living-release-candidate-") as tmp:
        tmp=Path(tmp)
        with zipfile.ZipFile(preview) as z:
            pdf=tmp/"book.pdf";pdf.write_bytes(z.read("book.pdf"))
        package=tmp/"package"
        manifest=build(repo,book,version,pdf,receipt,mapping,package,directory)
        require("qa_only" not in manifest,"QA package forbidden")
        raw=(package/"manifest.json").read_bytes()
        require(raw==canonical(manifest),"manifest serialization differs")
        seen=set()
        for a in manifest["assets"]:
            blob=package/"blobs"/a["sha256"]
            data=blob.read_bytes()
            require(len(data)==a["bytes"] and digest(data)==a["sha256"],"asset mismatch")
            seen.add(a["sha256"])
        require(seen=={p.name for p in (package/"blobs").iterdir()},"unexpected package blob")
        # Export only selected learner content; keep full source archive local.
        out.mkdir(parents=True,exist_ok=False)
        shutil.copy2(package/"manifest.json",out/"manifest.json")
        shutil.copytree(package/"blobs",out/"blobs")
        audit={"schema_version":1,"state":"release_candidate_not_staged","book":book,"version":version,"source_commit":source,"pdf_sha256":manifest["pdf_sha256"],"manifest_sha256":digest(raw),"elements":len(manifest["elements"]),"assets":len(manifest["assets"]),"blob_bytes":sum((package/"blobs"/h).stat().st_size for h in seen),"editorial_review":mapping["editorial_review"],"artifacts":selection,"deployment_authorized":False,"uploaded":False}
        (out/"candidate-receipt.json").write_bytes(canonical(audit))
        return audit
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("repo","book","source","version","directory","decisions","out"):p.add_argument("--"+key,required=True)
    a=p.parse_args()
    path=Path(a.decisions)
    require(0<path.stat().st_size<=2*1024*1024,"invalid decision size")
    print(json.dumps(assemble(Path(a.repo),a.book,a.source,a.version,Path(a.directory),json.loads(path.read_bytes()),Path(a.out)),ensure_ascii=False))
if __name__=="__main__":main()
