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
    output.write_text(json.dumps({"items":results,"failed":failures},ensure_ascii=False))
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
