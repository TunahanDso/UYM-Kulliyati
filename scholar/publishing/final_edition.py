"""Publish explicit first-edition intents using successful independent CI artifacts.
No author scripts run in either verification or privileged publication jobs."""
import argparse,hashlib,io,json,os,re,subprocess,urllib.request,urllib.parse,zipfile
from pathlib import Path
from discover_books import api,canonical_sources,canonical_text,book_entries,tree,build_identity
from manifest import build_manifest
from publish import BUCKET,ENDPOINT,upload_verified
REPO="TunahanDso/UYM-Kulliyati"
RID=1320501179
BOOK=re.compile(r"UYM-(?!000)[0-9]{3}")
SHA=re.compile(r"[a-f0-9]{40}")
DIGEST=re.compile(r"sha256:[a-f0-9]{64}")
def sha(data):return hashlib.sha256(data).hexdigest()
def read_intent(main,book):
    d=json.loads(canonical_text(main,"books/"+book+"/final-edition.json"))
    if d.get("schema_version")!=1 or d.get("book_id")!=book or d.get("version")!="1.0.0" or d.get("scope")!="educational_first_edition" or type(d.get("required_chapters")) is not int or not 1<=d["required_chapters"]<=100:raise ValueError("invalid final intent")
    if d.get("acceptance_workflow")!=".github/workflows/build-"+book.lower()+".yml":raise ValueError("unexpected acceptance workflow")
    return d
def artifact(run,name_choices,limit):
    pages=api(f"actions/runs/{run}/artifacts?per_page=100","--paginate","--slurp")
    rows=[x for p in pages for x in p["artifacts"] if x["name"] in name_choices and not x["expired"]]
    if len(rows)!=1:raise ValueError("missing or ambiguous accepted artifact")
    a=rows[0]
    if not DIGEST.fullmatch(a.get("digest","")) or not 0<a["size_in_bytes"]<=limit:raise ValueError("artifact metadata")
    raw=subprocess.check_output(["gh","api",f"repos/{REPO}/actions/artifacts/{int(a['id'])}/zip"])
    if len(raw)>limit or "sha256:"+sha(raw)!=a["digest"]:raise ValueError("artifact digest")
    return a,raw
def member(raw,name,limit):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        rows=[i for i in z.infolist() if i.filename==name]
        if len(rows)!=1 or rows[0].is_dir() or rows[0].file_size>limit:raise ValueError("invalid member "+name)
        return z.read(rows[0])
def workflow_blob(commit,path):
    return api("contents/"+path+"?ref="+commit)["sha"]
def verify_one(main,book,source,out):
    intent=read_intent(main,book)
    workflow=intent["acceptance_workflow"]
    # Only the exact successful main-branch acceptance run with identical book,
    # shared inputs and workflow is eligible. No PR or author branch artifacts.
    runs=api("actions/workflows/"+workflow.rsplit("/",1)[1]+"/runs?branch=main&status=success&per_page=30")["workflow_runs"]
    expected=build_identity(main,book)
    trusted=workflow_blob(main,workflow)
    for run in runs:
        if (run.get("status"),run.get("conclusion"),run.get("head_branch"),run.get("path"),run.get("run_attempt"))!=("completed","success","main",workflow,1):continue
        if run.get("event") not in ("push","workflow_dispatch") or run.get("repository",{}).get("id")!=RID or run.get("head_repository",{}).get("id")!=RID:continue
        head=run["head_sha"]
        if not SHA.fullmatch(head) or build_identity(head,book)!=expected or workflow_blob(head,workflow)!=trusted:continue
        n=int(run["id"])
        a,raw=artifact(n,{book+"-draft-PDF",book+"-reviewed-candidate-PDF",book+"-final-candidate"},41943040)
        _,proof=artifact(n,{book+"-technical-evidence"},8388608)
        if member(proof,"source.txt",128).decode().strip()!=head:raise ValueError("acceptance source mismatch")
        pdf=member(raw,"main.pdf",33554432)
        if member(proof,"pdf.sha256",1024).decode().split()[0]!=sha(pdf):raise ValueError("acceptance PDF mismatch")
        folder=out/book;folder.mkdir()
        path=folder/"book.pdf";path.write_bytes(pdf)
        subprocess.run(["qpdf","--check",str(path)],check=True)
        pages=int(subprocess.check_output(["qpdf","--show-npages",str(path)]))
        cover=subprocess.check_output(["pdftotext","-f","1","-l","1",str(path),"-"],text=True)
        if "1.0.0" not in cover or pages<intent["required_chapters"]:raise ValueError("wrong first-edition cover or page count")
        receipt={"book":book,"source":source,"head":head,"run":str(n),"artifact":str(a["id"]),"digest":a["digest"],"sha":sha(pdf),"bytes":len(pdf),"pages":pages,"chapters":intent["required_chapters"]}
        (folder/"receipt.json").write_text(json.dumps(receipt))
        print("FINAL_CANDIDATE_VERIFIED",book,pages,n,flush=True)
        return True
    print("WAITING_FOR_ACCEPTANCE",book,flush=True);return False
def verify(out):
    main=api("branches/main")["commit"]["sha"]
    out.mkdir()
    (out/"status.txt").write_text("First-edition verification results\n")
    for row in canonical_sources(main):
        book=row["book"]
        entries=tree(book_entries(main)[book])["tree"]
        if not any(x["path"]=="final-edition.json" and x["type"]=="blob" for x in entries):continue
        try:verify_one(main,book,row["sha"],out)
        except Exception as e:
            import shutil
            shutil.rmtree(out/book,ignore_errors=True)
            print("FINAL_VERIFICATION_FAILED",book,type(e).__name__,str(e)[:300],flush=True)
def call(payload):
    url=os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
    url+=("&" if "?" in url else "?")+urllib.parse.urlencode({"audience":"urn:uym-scholar:final-ci:v1"})
    req=urllib.request.Request(url,headers={"Authorization":"Bearer "+os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
    with urllib.request.urlopen(req,timeout=15) as res:token=json.load(res)["value"]
    req=urllib.request.Request("https://mdknugxofamcvjbxyhcy.supabase.co/functions/v1/scholar-final-ci",data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"},method="POST")
    with urllib.request.urlopen(req,timeout=40) as res:return json.load(res)
def publish_one(folder):
    d=json.loads((folder/"receipt.json").read_text())
    book=folder.name
    if not BOOK.fullmatch(book) or d["book"]!=book or not SHA.fullmatch(d["source"]) or not SHA.fullmatch(d["head"]):raise ValueError("receipt identity")
    pdf=folder/"book.pdf"
    if pdf.is_symlink() or pdf.stat().st_size!=d["bytes"] or not 1<=d["bytes"]<=33554432 or sha(pdf.read_bytes())!=d["sha"]:raise ValueError("verified bytes changed")
    main=api("branches/main")["commit"]["sha"]
    intent=read_intent(main,book)
    if build_identity(main,book)!=build_identity(d["head"],book) or build_identity(main,book)!=build_identity(d["source"],book):raise ValueError("accepted source no longer current")
    state=call({"action":"state","book":book})
    if state["releases"] and not state["releases"][0]["version"].startswith("0."):
        print("FINAL_PRESERVED",book);return
    if len(state["catalog"])!=1 or state["catalog"][0]["source_commit"]!=d["source"]:
        print("WAITING_FOR_CATALOG",book);return
    c=state["catalog"][0]
    if len(c["chapters"])!=d["chapters"] or d["chapters"]!=intent["required_chapters"] or not all(x["included"] and x["status"]=="draft" for x in c["chapters"]):raise ValueError("incomplete catalog")
    m=build_manifest(book,"1.0.0",c["title"],pdf,d["source"])
    if m["artifact"]["sha256"]!=d["sha"]:raise ValueError("manifest digest")
    import boto3
    from botocore.config import Config
    s3=boto3.client("s3",endpoint_url=ENDPOINT,region_name="auto",config=Config(s3={"addressing_style":"path"},request_checksum_calculation="when_required",response_checksum_validation="when_required"))
    upload_verified(s3,BUCKET,pdf,m)
    result=call({"action":"activate","receipt":{"p_book":book,"p_source":d["source"],"p_sha":d["sha"],"p_bytes":d["bytes"],"p_pages":d["pages"],"p_run":d["run"],"p_artifact":d["artifact"],"p_digest":d["digest"]}})
    if result["state"] in ("source_advanced","final_preserved"):
        print(result["state"],book);return
    if result.get("state")!="active_final" or result.get("object_key")!=m["artifact"]["key"]:raise ValueError("activation response")
    active=call({"action":"state","book":book})["releases"]
    if len(active)!=1 or active[0]["version"]!="1.0.0" or active[0]["sha256"]!=d["sha"]:raise ValueError("final readback mismatch")
    print("ACTIVE_FINAL_VERIFIED",book,"1.0.0",d["pages"],flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["verify","publish"]);p.add_argument("folder",type=Path);a=p.parse_args()
    if a.mode=="verify":verify(a.folder)
    else:
        failed=False
        for folder in sorted(a.folder.iterdir()):
            if not folder.is_dir():continue
            try:publish_one(folder)
            except Exception as e:failed=True;print("FINAL_PUBLICATION_FAILED",folder.name,type(e).__name__,str(e)[:300],flush=True)
        if failed:raise SystemExit(1)
if __name__=="__main__":main()
