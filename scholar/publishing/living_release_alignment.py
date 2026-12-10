"""Read-only Living Book release alignment checks. Never stages or activates.

The active snapshot must originate from trusted release authority for real use.
A checked-in snapshot is diagnostic only and is not deployment authorization.
"""
import argparse
import json
from pathlib import Path
import zipfile
from build_living_package import BOOK,COMMIT,SHA,VERSION,MAX_MANIFEST,MAX_BLOB,MAX_TOTAL,canonical,digest,require
from verify_living_review import check_archive,json_member

def identity(book,version,source,sha):
    require(isinstance(book,str) and BOOK.fullmatch(book) and isinstance(version,str) and VERSION.fullmatch(version) and isinstance(source,str) and COMMIT.fullmatch(source) and isinstance(sha,str) and SHA.fullmatch(sha),"invalid release identity")
    return {"book":book,"version":version,"source_commit":source,"pdf_sha256":sha}

def active_identity(row):
    require(row.get("active") is True,"inactive release")
    return identity(row["book_id"],row["version"],row["source_commit"],row["sha256"])

def compare(active,candidate):
    differences=[k for k in active if active[k]!=candidate.get(k)]
    return {"state":"identity_match_only" if not differences else "blocked_release_mismatch","active":active,"candidate":candidate,"different_fields":differences,"deployment_authorized":False}

def candidate_alignment(archive,selection,row):
    check_archive(archive,selection,128*1024*1024)
    with zipfile.ZipFile(archive) as z:
        # Only exact learner files and a candidate receipt; never extract arbitrary paths.
        seen=set();total=0
        for i in z.infolist():
            name=i.filename
            require(not i.is_dir() and name not in seen and (name in ("manifest.json","candidate-receipt.json") or (name.startswith("blobs/") and SHA.fullmatch(name[6:]))),"unexpected candidate member")
            require(0<i.file_size<=MAX_BLOB,"invalid candidate member size")
            total+=i.file_size;require(total<=MAX_TOTAL+MAX_MANIFEST+65536,"oversized candidate")
            seen.add(name)
        m=json_member(z,"manifest.json",MAX_MANIFEST)
        r=json_member(z,"candidate-receipt.json",65536)
        require(m["schema_version"]==1 and "qa_only" not in m and r["state"]=="release_candidate_not_staged" and r.get("deployment_authorized") is False,"invalid candidate")
        c=identity(m["book_id"],m["version"],m["source_commit"],m["pdf_sha256"])
        require(all(r.get(k)==v for k,v in c.items()),"receipt release differs")
        require(digest(z.read("manifest.json"))==r["manifest_sha256"],"manifest hash mismatch")
        require(len(m["elements"])==r["elements"] and len(m["assets"])==r["assets"],"candidate counts differ")
        expected={"manifest.json","candidate-receipt.json"};blob_total=0
        for a in m["assets"]:
            h=a["sha256"];require(SHA.fullmatch(h) and type(a["bytes"]) is int and 0<a["bytes"]<=MAX_BLOB,"invalid asset")
            name="blobs/"+h
            info=z.getinfo(name);require(info.file_size==a["bytes"],"asset length differs")
            require(digest(z.read(info))==h,"asset hash differs")
            if name not in expected:blob_total+=info.file_size
            expected.add(name)
        require(expected==seen and blob_total==r["blob_bytes"],"candidate blob inventory differs")
    result=compare(active_identity(row),c)
    result["manifest_sha256"]=r["manifest_sha256"]
    return result

def pdf_identity(archive,selection,receipt,book,source):
    check_archive(archive,selection,40*1024*1024)
    require(receipt["state"]=="verified_candidate" and receipt["book"]==book and receipt["source"]==source,"wrong verified PDF receipt")
    require(receipt["candidate_id"]==selection["id"] and receipt["candidate_digest"]==selection["digest"],"receipt names another archive")
    with zipfile.ZipFile(archive) as z:
        entries=[i for i in z.infolist() if i.filename=="book.pdf"]
        require(len(entries)==1 and 0<entries[0].file_size<=MAX_BLOB,"invalid archived PDF")
        raw=z.read(entries[0])
    sha=digest(raw)
    require(raw.startswith(b"%PDF-") and sha==receipt["artifact"]["sha256"] and len(raw)==receipt["artifact"]["bytes"],"verified PDF bytes differ")
    return sha,len(raw)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--active",required=True,type=Path)
    p.add_argument("--candidate",required=True,type=Path)
    p.add_argument("--selection",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    result=candidate_alignment(a.candidate,json.loads(a.selection.read_text()),json.loads(a.active.read_text()))
    a.out.write_bytes(canonical(result))
    print(json.dumps(result,ensure_ascii=False))
if __name__=="__main__":main()
