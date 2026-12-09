"""Independent editorial sync. Never build PDFs or execute authoring scripts."""
import argparse,json,re,subprocess,tempfile
from pathlib import Path
from preview_catalog import inspect
from discover_books import discover,canonical_books,api,BOOK,SHA

def sources():
    pages=api("branches?per_page=100","--paginate","--slurp")
    refs=[x for page in pages for x in page]
    main=next(x["commit"]["sha"] for x in refs if x["name"]=="main")
    return discover(refs,canonical_books(main))

def read_registry():
    import base64
    sha=api("branches/main")["commit"]["sha"]
    if not SHA.fullmatch(sha):raise ValueError("invalid registry source")
    def read_file(path):
        obj=api("contents/"+path+"?ref="+sha)
        if obj.get("encoding")!="base64":raise ValueError("invalid registry file")
        return base64.b64decode(obj["content"]).decode("utf-8")
    meta=json.loads(read_file("engineering-plan.json"))["books"]
    tags={b["book_id"]:b for b in meta}
    if len(tags)!=len(meta):raise ValueError("duplicate engineering metadata")
    rows=[]
    for line in read_file("CATALOG.md").splitlines():
        m=re.fullmatch(r"\| \[(UYM-\d{3})\]\(books/(UYM-\d{3})/\) \| ([^|]+) \| [^|]+ \|",line)
        if not m:continue
        book,path,title=m.groups()
        if book!=path or not BOOK.fullmatch(book) or not 1<=len(title.strip())<=300:raise ValueError("invalid plan row")
        t=tags.get(book,{})
        if t and t["title"]!=title.strip():raise ValueError("plan title mismatch")
        rows.append({"book_id":book,"title":title.strip(),"department":t.get("department"),"category":t.get("category")})
    ids={x["book_id"] for x in rows}
    if not rows or len(ids)!=len(rows) or not set(tags)<=ids:raise ValueError("invalid registry")
    return {"kind":"plan","source_commit":sha,"books":rows}

def collect(output):
    results=[];failures=[]
    for row in sources():
        book,sha=row["book"],row["sha"]
        try:
            subprocess.run(["git","fetch","--depth=1","origin",sha],check=True)
            with tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)/"source"
                subprocess.run(["git","worktree","add","--detach",str(root),sha],check=True)
                try:
                    if subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()!=sha:raise ValueError("source mismatch")
                    meta=inspect(book,root/"books"/book)
                    results.append({**meta,"source_commit":sha})
                finally:
                    subprocess.run(["git","worktree","remove","--force",str(root)],check=True)
        except Exception as e:
            print(book,"catalog inspection failed:",type(e).__name__)
            failures.append(book)
    output.write_text(json.dumps({"items":results,"failed":failures,"registry":read_registry()},ensure_ascii=False))
    print("Inspected",len(results),"books; failures",len(failures))

def apply(path):
    import os, urllib.request, urllib.parse, urllib.error
    data=json.loads(path.read_text());failures=list(data["failed"])
    url=os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
    url+=("&" if "?" in url else "?")+urllib.parse.urlencode({"audience":"urn:uym-scholar:editorial-sync:v1"})
    req=urllib.request.Request(url,headers={"Authorization":"Bearer "+os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
    with urllib.request.urlopen(req,timeout=15) as response:
        token=json.load(response)["value"]
    endpoint="https://mdknugxofamcvjbxyhcy.supabase.co/functions/v1/scholar-ci-editorial"
    registry=data["registry"]
    if read_registry()!=registry:raise RuntimeError("registry advanced; retry next cycle")
    req=urllib.request.Request(endpoint,data=json.dumps(registry,ensure_ascii=False).encode(),headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"},method="POST")
    with urllib.request.urlopen(req,timeout=35) as response:
        receipt=json.load(response)
    if receipt.get("state")!="plan_synced":raise RuntimeError("registry receipt mismatch")
    print("Planned catalogue",len(registry["books"]),"rows; changed",receipt["changed"])
    current={x["book"]:x["sha"] for x in sources()}
    for d in data["items"]:
        book,sha=d["book_id"],d["source_commit"]
        if not BOOK.fullmatch(book) or not SHA.fullmatch(sha):raise ValueError("invalid source")
        if current.get(book)!=sha:
            print(book,"source advanced; retry next cycle");continue
        try:
            payload={k:d[k] for k in ("book_id","title","source_commit","chapters")}
            req=urllib.request.Request(endpoint,data=json.dumps(payload,ensure_ascii=False).encode(),headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"},method="POST")
            with urllib.request.urlopen(req,timeout=35) as response:
                state=json.load(response)["state"]
            if state not in ("synced","unchanged","final_preserved"):raise ValueError("unknown receipt")
            print(book,state,d["draft_chapters"],"/",d["total_chapters"])
        except urllib.error.HTTPError as e:
            print(book,"sync HTTP",e.code);failures.append(book)
        except Exception as e:
            print(book,"sync failed:",type(e).__name__);failures.append(book)
    if failures:raise SystemExit("Catalog sync failures: "+",".join(failures))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["collect","apply"])
    p.add_argument("--file",type=Path,required=True)
    a=p.parse_args()
    if a.mode=="collect":collect(a.file)
    else:apply(a.file)

if __name__=="__main__":main()
