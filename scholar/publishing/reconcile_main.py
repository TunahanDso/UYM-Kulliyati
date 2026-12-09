"""Import only registered book trees, never author workflows or execute author code.
Run against a clean canonical main checkout with a repository-scoped GitHub token.
No force pushes. Concurrent main edits or divergent authoring require reconciliation.
"""
import json,os,re,subprocess,tempfile
from pathlib import Path

BOOK=re.compile(r"UYM-(?!000)[0-9]{3}")
BRANCH=re.compile(r"refs/heads/work/uym-?((?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2}))-[a-z0-9][a-z0-9-]{0,100}")
SHA=re.compile(r"[a-f0-9]{40}")
RECORD="scholar/docs/BOOK-SOURCE-IMPORT.json"
REPO="TunahanDso/UYM-Kulliyati"

def git(*args,env=None,stdin=None,check=True):
    r=subprocess.run(["git",*args],env=env,input=stdin,text=True,capture_output=True)
    if check and r.returncode:raise RuntimeError("git "+args[0]+" failed: "+r.stderr[-500:])
    return r.stdout.strip() if r.returncode==0 else None
def object_at(ref,path):
    return git("rev-parse","--verify",ref+":"+path,check=False)
def ancestor(old,new):
    if old==new:return True
    if not SHA.fullmatch(old) or not SHA.fullmatch(new):raise ValueError("bad ancestry")
    r=json.loads(subprocess.check_output(["gh","api","repos/"+REPO+"/compare/"+old+"..."+new],text=True))
    return r["status"] in ("ahead","identical") and r["merge_base_commit"]["sha"]==old

def main():
    if os.environ.get("GITHUB_REPOSITORY")!=REPO:raise ValueError("wrong repository")
    git("fetch","--no-tags","--depth=1","origin","refs/heads/main")
    head=git("rev-parse","FETCH_HEAD")
    registry=git("show",head+":CATALOG.md")
    active=set(re.findall(r"^\| \[(UYM-[0-9]{3})\]\(books/\1/\)",registry,re.M))
    if not active or any(not BOOK.fullmatch(x) for x in active):raise ValueError("invalid catalogue")
    raw=json.loads(git("show",head+":"+RECORD))
    rows={x["book_id"]:x for x in raw["sources"]}
    if len(rows)!=len(raw["sources"]):raise ValueError("duplicate receipt")
    refs={}
    for line in git("ls-remote","--heads","origin","refs/heads/work/uym*").splitlines():
        sha,ref=line.split()
        m=BRANCH.fullmatch(ref)
        if m:
            book="UYM-"+m[1]
            if book in active:refs.setdefault(book,[]).append((ref,sha))
    changes=[];conflicts=[]
    for book,options in sorted(refs.items()):
        if len(options)!=1:conflicts.append(book+": ambiguous author branches");continue
        ref,source=options[0]
        if not SHA.fullmatch(source):raise ValueError("invalid ref")
        old=rows.get(book)
        if old and source==old["commit"]:continue
        path="books/"+book
        # Fetch the exact advertised revision, never run its scripts.
        git("fetch","--no-tags","--depth=1","origin",source)
        incoming=object_at(source,path)
        current=object_at(head,path)
        if not incoming or not current or git("cat-file","-t",incoming)!="tree":conflicts.append(book+": missing source");continue
        if incoming==current:continue
        if old:
            if current!=old["tree"] or not ancestor(old["commit"],source):
                conflicts.append(book+": main/author divergence");continue
        else:
            entries=set(git("ls-tree","--name-only",current).splitlines())
            if not entries<={"README.md","book.yml"}:conflicts.append(book+": existing main authoring");continue
        if not object_at(source,path+"/main.tex") or not any(object_at(source,path+"/"+name) for name in ("publication.json","chapters/manifest.yml","PLAN.md","book-plan.md")):
            conflicts.append(book+": no authored plan");continue
        # Shared build inputs must match canonical main before importing.
        if any(object_at(source,p)!=object_at(head,p) for p in ("shared","latexmkrc")):
            conflicts.append(book+": shared build inputs differ");continue
        changes.append((book,incoming,source))
    for msg in conflicts:print("CONFLICT",msg,flush=True)
    if not changes:
        print("No new source trees to import",flush=True);return
    with tempfile.TemporaryDirectory() as tmp:
        env={**os.environ,"GIT_INDEX_FILE":str(Path(tmp)/"index")}
        git("read-tree",head,env=env)
        for book,tree,source in changes:
            path="books/"+book
            git("rm","-r","--cached","--ignore-unmatch","--",path,env=env)
            git("read-tree","--prefix="+path+"/",tree,env=env)
            rows[book]={"book_id":book,"tree":tree,"commit":source}
            print("IMPORT",book,source,flush=True)
        raw["sources"]=[rows[k] for k in sorted(rows)]
        blob=git("hash-object","-w","--stdin",stdin=json.dumps(raw,ensure_ascii=False,indent=2)+"\n")
        git("update-index","--add","--cacheinfo","100644,"+blob+","+RECORD,env=env)
        tree=git("write-tree",env=env)
        parents=["-p",head]
        for source in sorted({x[2] for x in changes}):parents+=["-p",source]
        commit=git("-c","user.name=UYM Source Reconciler","-c","user.email=41898282+github-actions[bot]@users.noreply.github.com","commit-tree",tree,*parents,"-m","Reconcile canonical book sources from author branches")
        diff=set(git("diff-tree","--no-commit-id","--name-only","-r",head,commit).splitlines())
        allowed={x[0] for x in changes}
        if any(p!=RECORD and not (p.startswith("books/") and p.split("/")[1] in allowed) for p in diff):raise ValueError("unexpected changed path")
        # Normal fast-forward push; if main advanced the push is rejected.
        git("push","origin",commit+":refs/heads/main")
        print("IMPORTED",len(changes),"book trees into main",commit,flush=True)

if __name__=="__main__":main()
