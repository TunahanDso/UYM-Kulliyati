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
    from auto_preview import snapshot,request
    data=json.loads(path.read_text());failures=list(data["failed"])
    for d in data["items"]:
        book,sha=d["book_id"],d["source_commit"]
        if not BOOK.fullmatch(book) or not SHA.fullmatch(sha):raise ValueError("invalid source")
        try:
            c,a=snapshot(book)
            if a and not a["version"].startswith("0."):
                print(book,"final preserved");continue
            if c and c["source_commit"]==sha:
                print(book,"unchanged");continue
            if not any(x["book"]==book and x["sha"]==sha for x in sources()):
                print(book,"source advanced; retry next cycle");continue
            ok=request("rpc/scholar_editorial_set",{"p_book":book,"p_title":d["title"],"p_source":sha,"p_chapters":d["chapters"],"p_expected":c["source_commit"] if c else None})
            if ok is not True:raise RuntimeError("catalog changed concurrently")
            now,_=snapshot(book)
            if not now or now["source_commit"]!=sha:raise RuntimeError("catalog readback mismatch")
            print(book,"synced",d["draft_chapters"],"/",d["total_chapters"])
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
