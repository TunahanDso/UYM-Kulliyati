"""Prepare and stage an immutable PDF/Living Book pair.

The original verified PDF bytes are reused. The release version is assigned
before packaging, not by rewriting an existing published manifest.
No activation, credential acquisition or source execution in this module.
"""
import json
from pathlib import Path
import re
import shutil
import tempfile
import zipfile
from build_living_package import BOOK,COMMIT,SHA,VERSION,MAX_BLOB,MAX_MANIFEST,MAX_TOTAL,canonical,digest,require
from manifest import build_manifest
from publish import upload_verified,BUCKET
from stage_living_package import stage

def read_json(path,limit):
    require(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=limit,"invalid metadata file")
    return json.loads(path.read_bytes())

def check_pair(folder,expected_receipt_sha):
    """Expected digest must come from the independently approved pair receipt."""
    folder=Path(folder)
    require(SHA.fullmatch(expected_receipt_sha),"invalid trusted receipt digest")
    receipt_path=folder/"pair-receipt.json"
    r=read_json(receipt_path,65536)
    require(digest(receipt_path.read_bytes())==expected_receipt_sha,"pair receipt digest mismatch")
    require(r.get("state")=="paired_candidate_not_staged" and r.get("deployment_authorized") is False,"invalid pair state")
    pdf=folder/"book.pdf";cat=read_json(folder/"catalog.json",65536)
    require(pdf.is_file() and not pdf.is_symlink() and 0<pdf.stat().st_size<=MAX_BLOB,"invalid PDF file")
    require(BOOK.fullmatch(r["book"]) and COMMIT.fullmatch(r["source_commit"]) and VERSION.fullmatch(r["version"]),"invalid pair identity")
    require(cat.get("book_id")==r["book"] and cat.get("source_commit")==r["source_commit"],"catalog identity mismatch")
    p=build_manifest(r["book"],r["version"],cat["title"],pdf,r["source_commit"])
    require(p["artifact"]==r["pdf_artifact"] and cat["artifact"]["sha256"]==p["artifact"]["sha256"] and cat["artifact"]["bytes"]==p["artifact"]["bytes"] and cat["artifact"]["pages"]==r["pages"],"PDF identity mismatch")
    require(digest((folder/"catalog.json").read_bytes())==r["catalog_sha256"],"catalog digest mismatch")
    living=folder/"living";m=read_json(living/"manifest.json",MAX_MANIFEST)
    require("qa_only" not in m and m["schema_version"]==1 and m["book_id"]==r["book"] and m["version"]==r["version"] and m["source_commit"]==r["source_commit"] and m["pdf_sha256"]==p["artifact"]["sha256"] and m["pages"]==r["pages"],"Living Book identity mismatch")
    require(digest((living/"manifest.json").read_bytes())==r["living_manifest_sha256"],"Living Book manifest mismatch")
    require(len(m["elements"])==r["elements"] and len(m["assets"])==r["assets"],"material counts mismatch")
    require(m["elements"] or m["assets"],"empty Living Book")
    seen=set();total=0
    for a in m["assets"]:
        h=a["sha256"];require(SHA.fullmatch(h) and type(a["bytes"]) is int and 0<a["bytes"]<=MAX_BLOB,"invalid blob metadata")
        path=living/"blobs"/h
        require(path.is_file() and not path.is_symlink() and path.stat().st_size==a["bytes"],"blob length mismatch")
        require(digest(path.read_bytes())==h,"blob digest mismatch")
        if h not in seen:total+=a["bytes"];seen.add(h)
        require(total<=MAX_TOTAL,"asset size limit")
    require({x.name for x in (living/"blobs").iterdir()}==seen,"unexpected blob")
    require(total==r["blob_bytes"],"blob total mismatch")
    return r,p,m

def stage_pair(folder,expected_receipt_sha,s3,read_active,source_is_current,*,pdf_upload=upload_verified,living_stage=stage):
    """Trusted caller must authenticate approval and supply live snapshot callbacks.

    Stage only for a *new* PDF hash. An existing active PDF cannot be modified
    through this path. Both uploads/readbacks complete before any caller can
    request activation. A later CAS activation remains a separate operation.
    """
    folder=Path(folder)
    r,p,m=check_pair(folder,expected_receipt_sha)
    before=read_active(r["book"])
    require(before is None or (before["book_id"]==r["book"] and before.get("active") is True),"invalid active snapshot")
    if before:
        require(VERSION.fullmatch(before["version"]) and SHA.fullmatch(before["sha256"]) and COMMIT.fullmatch(before["source_commit"]),"invalid active identity")
        require(before["version"].startswith("0."),"final release preserved")
        require(tuple(map(int,r["version"].split(".")))>tuple(map(int,before["version"].split("."))),"new version must advance")
        require(before["sha256"]!=p["artifact"]["sha256"],"existing PDF needs separate manifest promotion")
    require(r["version"].startswith("0."),"preview pair only")
    require(source_is_current(r["book"],r["source_commit"],before),"source no longer eligible")
    # Objects are addressed by new PDF hash and release version; current
    # learner API cannot select them until the active DB release switches.
    pdf_upload(s3,BUCKET,folder/"book.pdf",p)
    require(read_active(r["book"])==before and source_is_current(r["book"],r["source_commit"],before),"release changed during PDF staging")
    result=living_stage(folder/"living",s3,None)
    require(result.get("state")=="package_staged_verified" and result.get("release")==p["artifact"]["sha256"] and result.get("manifest_sha256")==r["living_manifest_sha256"],"Living Book staging receipt differs")
    require(read_active(r["book"])==before and source_is_current(r["book"],r["source_commit"],before),"release changed during Living Book staging")
    return {"state":"paired_objects_verified_not_activated","book":r["book"],"version":r["version"],"source_commit":r["source_commit"],"pdf_sha256":p["artifact"]["sha256"],"living_manifest_sha256":r["living_manifest_sha256"],"pair_receipt_sha256":expected_receipt_sha,"expected_active":before,"activation_required":True}
