"""Explicit trusted staging of a previously built Living Book package.
No activation of PDF release, no database writes. Credentials never enter build jobs.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
from build_living_package import BOOK, SHA, COMMIT, MAX_MANIFEST, MAX_BLOB, MAX_TOTAL, require, digest

ENDPOINT="https://17f8946d060778e011c633e17f449327.r2.cloudflarestorage.com"
BUCKET="uym-scholar-books-staging"

def upload(s3,key,data,media):
    from botocore.exceptions import ClientError
    sha=digest(data)
    try:
        s3.put_object(Bucket=BUCKET,Key=key,Body=data,ContentType=media,ContentLength=len(data),IfNoneMatch="*",Metadata={"sha256":sha})
    except ClientError as e:
        if e.response.get("ResponseMetadata",{}).get("HTTPStatusCode")!=412:raise
    body=s3.get_object(Bucket=BUCKET,Key=key)["Body"]
    try:
        h=hashlib.sha256();n=0
        while chunk:=body.read(1024*1024):
            n+=len(chunk);h.update(chunk)
            require(n<=len(data),"object verification failed")
    finally:body.close()
    require(n==len(data) and h.hexdigest()==sha,"object verification failed")

def stage(folder,s3,expected=None):
    raw=(folder/"manifest.json").read_bytes()
    require(len(raw)<=MAX_MANIFEST,"manifest too large")
    m=json.loads(raw);require("qa_only" not in m,"QA packages cannot be staged");book=m["book_id"];release=m["pdf_sha256"];source=m["source_commit"]
    require(m["schema_version"]==1 and BOOK.fullmatch(book) and SHA.fullmatch(release) and COMMIT.fullmatch(source),"invalid package identity")
    prefix=f"books/{book}/living/{release}/v1/"
    seen=set();total=0
    for a in m["assets"]:
        sha=a["sha256"];require(SHA.fullmatch(sha) and type(a["bytes"]) is int and 0<a["bytes"]<=MAX_BLOB,"invalid blob")
        if sha in seen:continue
        data=(folder/"blobs"/sha).read_bytes()
        total+=len(data);require(total<=MAX_TOTAL and len(data)==a["bytes"] and digest(data)==sha,"asset mismatch")
        upload(s3,prefix+"blobs/"+sha,data,a["media_type"]);seen.add(sha)
    # Immutable manifest revisions; a small compare-and-swap pointer selects one.
    manifest_sha=digest(raw)
    upload(s3,prefix+"manifests/"+manifest_sha+".json",raw,"application/json")
    from botocore.exceptions import ClientError
    pointer_key=prefix+"current.json"
    previous=None
    try:
        obj=s3.get_object(Bucket=BUCKET,Key=pointer_key)
        body=obj["Body"]
        try:old=body.read(2049)
        finally:body.close()
        require(len(old)<=2048,"invalid previous pointer")
        previous=json.loads(old).get("manifest_sha256")
        require(SHA.fullmatch(previous or ""),"invalid previous pointer")
        etag=obj["ETag"]
    except ClientError as e:
        if e.response.get("ResponseMetadata",{}).get("HTTPStatusCode")!=404:raise
    if previous!=manifest_sha:
        require(previous==expected,"package pointer changed; explicit expected revision required")
        pointer=json.dumps({"schema_version":1,"manifest_sha256":manifest_sha},sort_keys=True,separators=(",",":")).encode()
        s3.put_object(Bucket=BUCKET,Key=pointer_key,Body=pointer,ContentType="application/json",ContentLength=len(pointer),Metadata={"sha256":digest(pointer)},**({"IfMatch":etag} if previous else {"IfNoneMatch":"*"}))
        obj=s3.get_object(Bucket=BUCKET,Key=pointer_key)
        body=obj["Body"]
        try:actual=body.read(2049)
        finally:body.close()
        require(actual==pointer,"package pointer verification failed")
    return {"book":book,"release":release,"manifest_sha256":manifest_sha,"assets":len(seen),"state":"package_staged_verified"}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--folder",required=True);p.add_argument("--expected-revision");a=p.parse_args()
    require(os.environ.get("SCHOLAR_R2_ENDPOINT")==ENDPOINT and os.environ.get("SCHOLAR_R2_BUCKET")==BUCKET,"refusing non-staging destination")
    import boto3
    from botocore.config import Config
    s3=boto3.client("s3",endpoint_url=ENDPOINT,region_name="auto",config=Config(s3={"addressing_style":"path"},request_checksum_calculation="when_required",response_checksum_validation="when_required"))
    require(a.expected_revision is None or SHA.fullmatch(a.expected_revision),"invalid expected revision")
    print(json.dumps(stage(Path(a.folder),s3,a.expected_revision)))
if __name__=="__main__":main()
