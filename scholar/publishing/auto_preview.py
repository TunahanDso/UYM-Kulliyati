"""Trusted publisher for an approved CI preview; no book-source code is executed here.
Server credentials are used only in the isolated publication job.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request
from urllib.parse import urlencode
import boto3
from botocore.config import Config
from manifest import build_manifest
from publish import BUCKET, ENDPOINT, SUPABASE, upload_verified, verify_pdf

BOOKS={
 "UYM-004":"Modern Gömülü Sistem Mimarisi",
 "UYM-005":"Güç Elektroniği, Elektrik Makineleri ve Hareket Sistemleri",
 "UYM-006":"Modern Robotik: Kinematik, Dinamik ve Hareket",
 "UYM-007":"Algılama, Sensör Füzyonu ve Makine Görüsü"
}
def request(route, payload=None):
    key=os.environ.get("SCHOLAR_SUPABASE_PUBLISHER_KEY","")
    if not key.startswith("sb_secret_"): raise RuntimeError("Server publisher credential missing")
    req=urllib.request.Request(SUPABASE+"/rest/v1/"+route,
        headers={"apikey":key,"Content-Type":"application/json"},
        data=None if payload is None else json.dumps(payload).encode(),
        method="GET" if payload is None else "POST")
    with urllib.request.urlopen(req,timeout=30) as r:
        raw=r.read(256_001)
    if len(raw)>256_000: raise RuntimeError("Unexpected oversized response")
    return json.loads(raw)
def single(table,query):
    rows=request(table+"?"+urlencode(query))
    if not isinstance(rows,list) or len(rows)>1: raise ValueError("Expected at most one record")
    return rows[0] if rows else None
def snapshot(book):
    c=single("scholar_editorial_catalog",{"book_id":"eq."+book,"select":"source_commit,preview_version,preview_source_commit"})
    active=single("scholar_releases",{"book_id":"eq."+book,"active":"eq.true","select":"version,source_commit"})
    return c,active
def decision(book,source):
    c,a=snapshot(book)
    if a and not a["version"].startswith("0."): return False
    return not (a and c and a["source_commit"]==source and c["source_commit"]==source and c["preview_source_commit"]==source and c["preview_version"]==a["version"])
def publish(book,source,version,folder):
    if os.environ.get("SCHOLAR_R2_BUCKET")!=BUCKET or os.environ.get("SCHOLAR_R2_ENDPOINT")!=ENDPOINT: raise RuntimeError("Unexpected R2 destination")
    meta_path=folder/"catalog.json";pdf=folder/"book.pdf"
    if meta_path.stat().st_size>65536 or pdf.stat().st_size>104857600:raise ValueError("Candidate too large")
    d=json.loads(meta_path.read_text(encoding="utf-8"))
    if d.get("schema_version")!=1 or d.get("book_id")!=book or d.get("source_commit")!=source or d.get("title")!=BOOKS[book] or d.get("edition")!="preview":raise ValueError("Candidate identity mismatch")
    chapters=d["chapters"]
    if not 1<=len(chapters)<=100 or any(set(x)!={"number","title","status","included"} or x["number"]!=i or x["status"] not in ("draft","planned") or type(x["included"]) is not bool or (x["included"] and x["status"]!="draft") or not isinstance(x["title"],str) or not 1<=len(x["title"].strip())<=300 for i,x in enumerate(chapters,1)):raise ValueError("Invalid chapter metadata")
    included=[x["number"] for x in chapters if x["included"]]
    if not included or included!=list(range(1,len(included)+1)):raise ValueError("Invalid included chapters")
    if (d["total_chapters"],d["draft_chapters"],d["included_chapters"])!=(len(chapters),sum(x["status"]=="draft" for x in chapters),len(included)):raise ValueError("Invalid counts")
    manifest=build_manifest(book,version,BOOKS[book],pdf,source)
    a=manifest["artifact"];pages=verify_pdf(pdf)
    if d["artifact"]!={"sha256":a["sha256"],"bytes":a["bytes"],"pages":pages} or pages<len(included):raise ValueError("PDF receipt mismatch")
    c,active=snapshot(book)
    if active and not active["version"].startswith("0."):raise RuntimeError("Final editions cannot be replaced automatically")
    if active and c and active["source_commit"]==source and c["preview_source_commit"]==source and c["preview_version"]==active["version"]:
        print(book+": already active");return
    if active and tuple(map(int,active["version"].split(".")))>=tuple(map(int,version.split("."))):raise RuntimeError("Newer or equal active version")
    s3=boto3.client("s3",endpoint_url=ENDPOINT,region_name="auto",config=Config(s3={"addressing_style":"path"},request_checksum_calculation="when_required",response_checksum_validation="when_required"))
    upload_verified(s3,BUCKET,pdf,manifest)
    updated=request("rpc/scholar_editorial_set",{"p_book":book,"p_title":BOOKS[book],"p_source":source,"p_chapters":chapters,"p_expected":c["source_commit"] if c else None})
    if updated is not True:raise RuntimeError("Catalog changed; activation blocked")
    result=request("rpc/scholar_activate_preview",{"p_book":book,"p_source":source,"p_expected_version":active["version"] if active else None,"p_version":version,"p_sha":a["sha256"],"p_bytes":a["bytes"],"p_pages":pages})
    if result.get("object_key")!=a["key"]:raise RuntimeError("Activation response mismatch")
    c,active=snapshot(book)
    if not c or not active or c["preview_version"]!=version or c["preview_source_commit"]!=source or active["version"]!=version or active["source_commit"]!=source:raise RuntimeError("Readback mismatch")
    print(json.dumps({"book":book,"version":version,"source":source,"pages":pages,"sha256":a["sha256"],"state":"active_preview_verified"},ensure_ascii=False))
def main():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["check","publish"])
    p.add_argument("--book",required=True,choices=BOOKS)
    p.add_argument("--source",required=True)
    p.add_argument("--version")
    p.add_argument("--folder",type=Path)
    a=p.parse_args()
    if not re.fullmatch("[a-f0-9]{40}",a.source):raise ValueError("Invalid source")
    if a.mode=="check":
        print("true" if decision(a.book,a.source) else "false")
    else:
        if not a.folder or not a.version or not re.fullmatch(r"0\.1\.[1-9][0-9]{0,19}",a.version):raise ValueError("Invalid release version")
        publish(a.book,a.source,a.version,a.folder)
if __name__=="__main__":main()
