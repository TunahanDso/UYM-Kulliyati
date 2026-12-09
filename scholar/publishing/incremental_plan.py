"""Plan incremental preview builds against the authoritative published state.

Read-only REST queries; no book source is executed. A failed or missing publication
is not a checkpoint. An editorial-only source is a checkpoint only when its
catalog has no included chapters and there is no active release.
"""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from auto_preview import request
import oidc_preview
from auto_preview import ancestor

BOOK=re.compile(r"UYM-(?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2})")
SHA=re.compile(r"[a-f0-9]{40}")
VERSION=re.compile(r"(?:0|[1-9][0-9]*)[.](?:0|[1-9][0-9]*)[.](?:0|[1-9][0-9]*)")

def indexed(rows, allowed):
    result={}
    if not isinstance(rows,list):raise ValueError("invalid snapshot")
    for row in rows:
        book=row["book_id"]
        if book not in allowed or book in result:raise ValueError("ambiguous snapshot")
        result[book]=row
    return result

def select(items,catalog,releases):
    ids=set()
    for x in items:
        if not BOOK.fullmatch(x["book"]) or not SHA.fullmatch(x["sha"]) or x["book"] in ids:raise ValueError("invalid discovery")
        ids.add(x["book"])
    c=indexed(catalog,ids);a=indexed(releases,ids)
    pending=[];skipped=[]
    for x in items:
        book=x["book"];source=x["sha"];old=c.get(book);active=a.get(book)
        reason=None
        if active:
            version=active["version"]
            if not VERSION.fullmatch(version):raise ValueError("invalid active version")
            if version.split(".")[0]!="0":reason="final_preserved"
            elif old and old["source_commit"]==source and old["preview_source_commit"]==source and old["preview_version"]==version and active["source_commit"]==source:
                reason="unchanged_preview"
        if reason is None and old and old["source_commit"]==source:
            chapters=old.get("chapters")
            if isinstance(chapters,list) and chapters and all(isinstance(z,dict) and isinstance(z.get("included"),bool) for z in chapters):
                included=sum(z["included"] for z in chapters)
                if included==0 and not active:reason="unchanged_plan"
                elif included*5<len(chapters):reason="below_preview_threshold"
        if reason:skipped.append({"book":book,"reason":reason})
        else:pending.append(x)
    return {"include":pending,"skipped":skipped}

def read_state(items):
    catalog=[];releases=[]
    for start in range(0,len(items),50):
        batch=[x["book"] for x in items[start:start+50]]
        if any(not BOOK.fullmatch(x) for x in batch):raise ValueError("invalid book ID")
        if oidc_preview.enabled():
            c,a=oidc_preview.state(batch);catalog.extend(c);releases.extend(a);continue
        filt="in.("+",".join(batch)+")"
        # Fetch small metadata only; zero-content state determined separately
        # from chapter data for books without a release.
        c=request("scholar_editorial_catalog?"+urlencode({"book_id":filt,"select":"book_id,source_commit,preview_version,preview_source_commit"}))
        a=request("scholar_releases?"+urlencode({"book_id":filt,"active":"eq.true","select":"book_id,version,source_commit"}))
        ci=indexed(c,set(batch));ai=indexed(a,set(batch))
        for book,row in ci.items():
            if book not in ai and row["preview_version"] is None:
                rows=request("scholar_editorial_catalog?"+urlencode({"book_id":"eq."+book,"source_commit":"eq."+row["source_commit"],"select":"chapters"}))
                if len(rows)==1:row["chapters"]=rows[0]["chapters"]
        catalog.extend(ci.values());releases.extend(ai.values())
    return catalog,releases

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--discovery",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--snapshot",type=Path,help="Offline fixture instead of live REST queries")
    a=p.parse_args()
    items=json.loads(a.discovery.read_text())["include"]
    if a.snapshot:
        d=json.loads(a.snapshot.read_text());c,r=d["catalog"],d["releases"]
    else:c,r=read_state(items)
    if not a.snapshot and oidc_preview.enabled():
        # Build the latest synchronized source, not a moving branch head.
        # If authoring advances while compiling, verified ancestor snapshots remain publishable.
        by_id={row["book_id"]:row for row in c}
        selected=[]
        for x in items:
            row=by_id.get(x["book"])
            if not row or not ancestor(row["source_commit"],x["sha"]):continue
            selected.append({**x,"sha":row["source_commit"]})
        items=selected
        allowed={x["book"] for x in items}
        c=[row for row in c if row["book_id"] in allowed]
        r=[row for row in r if row["book_id"] in allowed]
    plan=select(items,c,r)
    a.output.write_text(json.dumps(plan,separators=(",",":"))+"\n")
    print("Pending:",len(plan["include"]),"Skipped:",len(plan["skipped"]))

if __name__=="__main__":main()
