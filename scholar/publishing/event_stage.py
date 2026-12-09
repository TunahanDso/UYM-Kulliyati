"""Trusted, separate-stage publication client. No database credentials or source execution."""
import hashlib,json,os,re,subprocess,urllib.request,urllib.parse
from pathlib import Path
from manifest import build_manifest
from publish import BUCKET,ENDPOINT,SUPABASE,verify_pdf,upload_verified
from botocore.config import Config
import boto3
BOOKS={"UYM-004":("work/uym-004-embedded-architecture","Modern Gömülü Sistem Mimarisi"),"UYM-005":("work/uym005-power-motion","Güç Elektroniği, Elektrik Makineleri ve Hareket Sistemleri"),"UYM-006":("work/uym-006-modern-robotics","Modern Robotik: Kinematik, Dinamik ve Hareket"),"UYM-007":("work/uym007-perception-foundations","Algılama, Sensör Füzyonu ve Makine Görüsü")}
def read_json(req,limit=131072):
    with urllib.request.urlopen(req,timeout=35) as response:
        data=response.read(limit+1)
    if len(data)>limit:raise ValueError("Oversized response")
    return json.loads(data)
def fresh(branch,sha):
    actual=subprocess.check_output(["gh","api","repos/TunahanDso/UYM-Kulliyati/git/ref/heads/"+branch,"--jq",".object.sha"],text=True).strip()
    if actual!=sha:raise RuntimeError("Source advanced; newer push will build")
def main():
    book=os.environ["BOOK"];source=os.environ["GITHUB_SHA"];run=os.environ["GITHUB_RUN_ID"];branch,title=BOOKS[book]
    if os.environ["GITHUB_REPOSITORY"]!="TunahanDso/UYM-Kulliyati" or os.environ["GITHUB_REF"]!="refs/heads/"+branch or os.environ["GITHUB_EVENT_NAME"]!="push" or not re.fullmatch("[a-f0-9]{40}",source) or not re.fullmatch("[1-9][0-9]{0,19}",run):raise ValueError("Unexpected event identity")
    fresh(branch,source)
    folder=Path("candidate");meta=folder/"catalog.json";pdf=folder/"book.pdf"
    if meta.stat().st_size>65536 or not 1<=pdf.stat().st_size<=104857600:raise ValueError("Candidate size")
    c=json.loads(meta.read_text(encoding="utf-8"))
    if c["book_id"]!=book or c["source_commit"]!=source or c["edition"]!="preview" or c["title"]!=title or c["schema_version"]!=1:raise ValueError("Candidate identity")
    version="0.1."+run
    manifest=build_manifest(book,version,title,pdf,source);a=manifest["artifact"];pages=verify_pdf(pdf)
    if c["artifact"]!={"sha256":a["sha256"],"bytes":a["bytes"],"pages":pages}:raise ValueError("PDF receipt mismatch")
    if os.environ.get("SCHOLAR_R2_ENDPOINT")!=ENDPOINT or os.environ.get("SCHOLAR_R2_BUCKET")!=BUCKET:raise ValueError("Unexpected storage")
    s3=boto3.client("s3",endpoint_url=ENDPOINT,region_name="auto",config=Config(s3={"addressing_style":"path"},request_checksum_calculation="when_required",response_checksum_validation="when_required"))
    upload_verified(s3,BUCKET,pdf,manifest)
    fresh(branch,source)
    # Mint only in isolated stage job, never pass the token to book code or logs.
    u=os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"];sep="&" if "?" in u else "?"
    token=read_json(urllib.request.Request(u+sep+urllib.parse.urlencode({"audience":"urn:uym-scholar:preview-publisher:v1"}),headers={"Authorization":"Bearer "+os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]}))["value"]
    payload={"catalog":c,"version":version,"object_key":a["key"]}
    req=urllib.request.Request(SUPABASE+"/functions/v1/scholar-ci-publisher",data=json.dumps(payload,ensure_ascii=False).encode(),headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"},method="POST")
    result=read_json(req)
    if result.get("state") not in ("active_preview","unchanged","final_preserved"):raise RuntimeError("Publication not confirmed")
    if result["state"]=="active_preview" and (result.get("version")!=version or result.get("object_key")!=a["key"]):raise RuntimeError("Publication receipt mismatch")
    print(json.dumps({"book":book,"source":source,"result":result},ensure_ascii=False))
if __name__=="__main__":main()
