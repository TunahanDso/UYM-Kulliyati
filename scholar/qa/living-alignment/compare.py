"""Compare a fresh compiler sidecar PDF with a pinned active-release artifact.
No equivalence claim based on text, rendered pixels, commit, or page count alone."""
import argparse,json
from pathlib import Path
import zipfile
from build_living_package import canonical,require
from living_release_alignment import active_identity,pdf_identity,candidate_alignment
from verify_living_review import check_archive,json_member

def receipt(path,selection):
    check_archive(path,selection,65536)
    with zipfile.ZipFile(path) as z:
        require(z.namelist()==["verification.json"],"invalid PDF verification archive")
        return json_member(z,"verification.json",65536)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--pins",type=Path,required=True);p.add_argument("--directory",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();d=json.loads(a.pins.read_text());folder=a.directory;row=d["snapshot"];active=active_identity(row)
    old=candidate_alignment(folder/"older_candidate.zip",d["older_candidate"],row)
    active_receipt=receipt(folder/"active_verification.zip",d["active_verification"])
    active_hash,active_bytes=pdf_identity(folder/"active_preview.zip",d["active_preview"],active_receipt,active["book"],active["source_commit"])
    require(active_hash==active["pdf_sha256"] and active_bytes==row["bytes"],"active archive differs from recorded database snapshot")
    fresh=json.loads((folder/"fresh-selection.json").read_text())
    fresh_receipt=receipt(folder/"fresh_verification.zip",fresh["verification"])
    fresh_hash,fresh_bytes=pdf_identity(folder/"fresh_preview.zip",fresh["preview"],fresh_receipt,active["book"],active["source_commit"])
    result={"state":"same_pdf_candidate_review_possible" if fresh_hash==active_hash else "new_pdf_and_living_release_required","active_snapshot":active,"active_bytes":active_bytes,"fresh_pdf_sha256":fresh_hash,"fresh_bytes":fresh_bytes,"old_candidate_alignment":old,"snapshot_is_diagnostic":True,"deployment_authorized":False}
    a.out.write_bytes(canonical(result));print(json.dumps(result,ensure_ascii=False))
if __name__=="__main__":main()
