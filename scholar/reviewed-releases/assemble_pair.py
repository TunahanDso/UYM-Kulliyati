"""Build one candidate bundle containing the exact independently verified PDF and Living Book."""
import argparse,json,shutil,tempfile,zipfile
from pathlib import Path
from assemble import assemble
from build_living_package import canonical,digest,require,MAX_BLOB
from manifest import build_manifest
from paired_release import check_pair

def create(repo,book,source,version,directory,decisions,out,verification_version="0.1.1"):
    directory=Path(directory);out=Path(out)
    with tempfile.TemporaryDirectory(prefix="uym-pair-") as tmp:
        tmp=Path(tmp);candidate=tmp/"candidate"
        audit=assemble(repo,book,source,version,directory,decisions,candidate,verification_version=verification_version)
        out.mkdir(parents=True,exist_ok=False)
        with zipfile.ZipFile(directory/"preview.zip") as z:
            # assemble already independently verified these exact archive bytes.
            for name,limit in (("book.pdf",MAX_BLOB),("catalog.json",65536)):
                info=z.getinfo(name);require(0<info.file_size<=limit,"invalid PDF member")
                (out/name).write_bytes(z.read(info))
        cat=json.loads((out/"catalog.json").read_bytes())
        p=build_manifest(book,version,cat["title"],out/"book.pdf",source)
        require(p["artifact"]["sha256"]==audit["pdf_sha256"],"candidate PDF changed")
        living=out/"living";living.mkdir()
        shutil.copy2(candidate/"manifest.json",living/"manifest.json")
        shutil.copytree(candidate/"blobs",living/"blobs")
        r={**audit,"state":"paired_candidate_not_staged","pdf_artifact":p["artifact"],"catalog_sha256":digest((out/"catalog.json").read_bytes()),"living_manifest_sha256":audit["manifest_sha256"],"pages":cat["artifact"]["pages"],"verification_version":verification_version}
        raw=canonical(r);(out/"pair-receipt.json").write_bytes(raw)
        check_pair(out,digest(raw))
        return {**r,"pair_receipt_sha256":digest(raw)}
def main():
    p=argparse.ArgumentParser()
    for k in ("repo","book","source","version","directory","decisions","out"):p.add_argument("--"+k,required=True)
    p.add_argument("--verification-version",default="0.1.1")
    a=p.parse_args()
    print(json.dumps(create(Path(a.repo),a.book,a.source,a.version,Path(a.directory),json.loads(Path(a.decisions).read_bytes()),Path(a.out),a.verification_version),ensure_ascii=False))
if __name__=="__main__":main()
