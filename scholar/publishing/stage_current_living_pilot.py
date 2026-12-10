"""One bounded, exact-artifact staging operation; no DB activation or book code."""
import argparse,json,zipfile,os
from pathlib import Path
from build_living_package import SHA,MAX_BLOB,MAX_TOTAL,MAX_MANIFEST,digest,require
from paired_release import check_pair
from publish import upload_verified,BUCKET,ENDPOINT
from stage_living_package import stage

ARCHIVE="75d6b21595f9da99891159261d825145d59a896f01ee55c3f3e3090624e1359f"
RECEIPT="4b4b6812579a1385ef0f16e71631a11f042401ecb4ee5aaf5bf710fb87caae6b"
BOOK="UYM-008"
VERSION="0.1.48546878763"
SOURCE="15edcd65fec10eff5e462c28ad9dd9769c15711f"
PDF="c95f290b2c5a478b53f21e24b4a6d49f7686f55bcaa7899be45757b36693ae6b"
MANIFEST="5d81cb9a66a1d522bc1f5590256d6123749a08dffd2be5754e35c095b954e306"
def checked(folder):
    r,p,m=check_pair(folder,RECEIPT)
    require((r["book"],r["version"],r["source_commit"],p["artifact"]["sha256"],r["living_manifest_sha256"])==(BOOK,VERSION,SOURCE,PDF,MANIFEST),"pilot identity differs")
    return r,p,m
def prepare(archive,folder):
    require(0<archive.stat().st_size<=40*1024*1024 and digest(archive.read_bytes())==ARCHIVE,"wrong candidate archive")
    folder.mkdir(exist_ok=False);(folder/"living"/"blobs").mkdir(parents=True)
    allowed={"book.pdf":MAX_BLOB,"catalog.json":65536,"pair-receipt.json":65536,"living/manifest.json":MAX_MANIFEST}
    seen=set();total=0
    with zipfile.ZipFile(archive) as z:
        for i in z.infolist():
            name=i.filename
            require(not i.is_dir() and name not in seen,"duplicate or directory member")
            limit=allowed.get(name)
            if limit is None:
                require(name.startswith("living/blobs/") and SHA.fullmatch(name[len("living/blobs/"):]),"unexpected archive path")
                limit=MAX_BLOB
            require(0<i.file_size<=limit,"invalid member length")
            total+=i.file_size;require(total<=MAX_TOTAL+MAX_BLOB+MAX_MANIFEST+131072,"archive expansion limit")
            (folder/name).write_bytes(z.read(i));seen.add(name)
    require(set(allowed)<=seen,"missing pair member")
    r,p,m=checked(folder)
    print(json.dumps({"state":"exact_pair_validated","book":BOOK,"version":VERSION,"pages":m["pages"],"elements":len(m["elements"]),"assets":len(m["assets"])}))
def upload(folder,out):
    require(os.environ.get("SCHOLAR_R2_ENDPOINT")==ENDPOINT and os.environ.get("SCHOLAR_R2_BUCKET")==BUCKET,"wrong storage destination")
    require(bool(os.environ.get("AWS_ACCESS_KEY_ID")) and bool(os.environ.get("AWS_SECRET_ACCESS_KEY")),"existing R2 publisher credentials unavailable")
    r,p,m=checked(folder)
    import boto3
    from botocore.config import Config
    s3=boto3.client("s3",endpoint_url=ENDPOINT,region_name="auto",config=Config(s3={"addressing_style":"path"},request_checksum_calculation="when_required",response_checksum_validation="when_required"))
    upload_verified(s3,BUCKET,folder/"book.pdf",p)
    result=stage(folder/"living",s3,None)
    require(result["manifest_sha256"]==MANIFEST and result["release"]==PDF and result["state"]=="package_staged_verified","stage receipt differs")
    # Verify the pointer even on idempotent retries, and verify its metadata.
    prefix=f"books/{BOOK}/living/{PDF}/v1/"
    obj=s3.get_object(Bucket=BUCKET,Key=prefix+"current.json")
    body=obj["Body"]
    try:raw=body.read(2049)
    finally:body.close()
    require(0<len(raw)<=2048 and digest(raw)==obj.get("Metadata",{}).get("sha256") and json.loads(raw)=={"schema_version":1,"manifest_sha256":MANIFEST},"pointer readback failed")
    result={"state":"paired_objects_verified_not_activated","book":BOOK,"version":VERSION,"source_commit":SOURCE,"pdf_sha256":PDF,"manifest_sha256":MANIFEST,"pair_receipt_sha256":RECEIPT,"pdf_bytes":p["artifact"]["bytes"],"assets":len(m["assets"]),"active_changed":False}
    out.write_text(json.dumps(result,sort_keys=True)+"\n");print(json.dumps(result))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["prepare","upload"]);p.add_argument("--folder",required=True,type=Path);p.add_argument("--archive",type=Path);p.add_argument("--out",type=Path)
    a=p.parse_args()
    if a.mode=="prepare":prepare(a.archive,a.folder)
    else:upload(a.folder,a.out)
