"""Validate and extract only the selected learner package into an isolated QA directory."""
import argparse,json,zipfile
from pathlib import Path
from build_living_package import require,digest,canonical
from living_release_alignment import candidate_alignment

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--archive",required=True,type=Path)
    p.add_argument("--digest",required=True)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    # Use the known candidate identity only in this isolated test; never live authorization.
    row={"book_id":"UYM-008","version":"0.1.1","source_commit":"63dc6fe766353391a6e1585af1fc6fc86e87ce88","sha256":"b3ef08d775bfed6125b5fae78aa22386ea03d9a98ccf6a4f06ae9294955b76f1","active":True}
    result=candidate_alignment(a.archive,{"digest":a.digest},row)
    require(result["state"]=="identity_match_only" and result["deployment_authorized"] is False,"fixture identity mismatch")
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/"blobs").mkdir()
    with zipfile.ZipFile(a.archive) as z:
        for name in z.namelist():
            (a.out/name).write_bytes(z.read(name))
    (a.out/"fixture-row.json").write_bytes(canonical(row))
if __name__=="__main__":main()
