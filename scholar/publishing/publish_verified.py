"""Prepare a verified CI artifact for trusted publication without running authoring code."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile
from auto_preview import snapshot, request, publish, validate_candidate
import oidc_preview

def extract(archive,receipt,book,source,version,folder):
    d=json.loads(receipt.read_text())
    if d.get("book")!=book or d.get("source")!=source:raise ValueError("verification identity mismatch")
    if archive.stat().st_size>41943040 or "sha256:"+hashlib.sha256(archive.read_bytes()).hexdigest()!=d.get("candidate_digest"):raise ValueError("archive digest mismatch")
    folder.mkdir(exist_ok=False)
    with zipfile.ZipFile(archive) as z:
        for name,limit in (("catalog.json",65536),("book.pdf",33554432)):
            entries=[i for i in z.infolist() if i.filename==name]
            if name=="book.pdf" and d["state"]=="verified_plan":
                if entries:raise ValueError("unexpected PDF")
                continue
            if len(entries)!=1 or entries[0].file_size>limit:raise ValueError("invalid artifact member")
            (folder/name).write_bytes(z.read(entries[0]))
    meta=json.loads((folder/"catalog.json").read_text())
    if meta.get("book_id")!=book or meta.get("source_commit")!=source:raise ValueError("candidate identity mismatch")
    if d["state"]=="verified_candidate":
        _,m,pages=validate_candidate(book,source,version,folder,d["pages"])
        a=m["artifact"];v=d["artifact"]
        if any(a[k]!=v[k] for k in ("sha256","bytes","media_type")):raise ValueError("verification artifact mismatch")
    elif d["state"]=="verified_plan":
        if meta["included_chapters"]!=0 or any(x["included"] is not False for x in meta["chapters"]):raise ValueError("invalid plan receipt")
    else:raise ValueError("unrecognized verification state")
    return d

def activate(folder,receipt,book,source,version):
    d=json.loads(receipt.read_text())
    if d.get("book")!=book or d.get("source")!=source:raise ValueError("verification identity mismatch")
    if d["state"]=="verified_candidate":
        publish(book,source,version,folder,d["pages"])
    elif d["state"]=="verified_plan":
        if oidc_preview.enabled():
            print(json.dumps({"book":book,"state":"editorial_sync_owns_plan"}));return
        c,active=snapshot(book)
        if active:
            print(json.dumps({"book":book,"state":"existing_release_preserved"}));return
        meta=json.loads((folder/"catalog.json").read_text())
        if meta.get("book_id")!=book or meta.get("source_commit")!=source or meta["included_chapters"]!=0 or any(x["included"] is not False for x in meta["chapters"]):raise ValueError("invalid plan")
        ok=request("rpc/scholar_editorial_set",{"p_book":book,"p_title":meta["title"],"p_source":source,"p_chapters":meta["chapters"],"p_expected":c["source_commit"] if c else None})
        if ok is not True:raise RuntimeError("catalog changed")
        c,_=snapshot(book)
        if not c or c["source_commit"]!=source:raise RuntimeError("plan readback mismatch")
        print(json.dumps({"book":book,"state":"verified_plan_registered"}))
    else:raise ValueError("unrecognized verification state")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["prepare","publish"])
    for k in ("archive","receipt","book","source","version","folder"):p.add_argument("--"+k,required=k!="archive")
    a=p.parse_args()
    if not re.fullmatch(r"UYM-(?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2})",a.book) or not re.fullmatch(r"[a-f0-9]{40}",a.source):raise ValueError("invalid identity")
    if a.mode=="prepare":
        if not a.archive:raise ValueError("archive required")
        extract(Path(a.archive),Path(a.receipt),a.book,a.source,a.version,Path(a.folder))
    else:activate(Path(a.folder),Path(a.receipt),a.book,a.source,a.version)

if __name__=="__main__":main()
