"""Discover authoring branches and authoring entrypoints in the canonical source tree.
Legacy work/uym-NNN-slug or work/uymNNN-slug branches remain supported.
A unique authoring branch takes precedence over the main-tree baseline.
"""
import base64, functools, json, re, subprocess
BRANCH=re.compile(r"work/uym-?((?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2}))-[a-z0-9][a-z0-9-]{0,100}")
BOOK=re.compile(r"UYM-(?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2})")
SHA=re.compile(r"[a-f0-9]{40}")
REPO="TunahanDso/UYM-Kulliyati"

def discover(refs, canonical_books=()):
    found={};conflicts=set();main_sha=None
    for row in refs:
        name=row["name"]
        if name=="main":
            main_sha=row["commit"]["sha"]
            if not SHA.fullmatch(main_sha):raise ValueError("invalid main head")
        m=BRANCH.fullmatch(name)
        if not m:continue
        sha=row["commit"]["sha"]
        if not SHA.fullmatch(sha):raise ValueError("invalid branch head")
        book="UYM-"+m[1]
        if book in found:conflicts.add(book)
        else:found[book]={"book":book,"branch":name,"sha":sha}
    if conflicts:raise ValueError("ambiguous authoring branches: "+", ".join(sorted(conflicts)))
    for book in canonical_books:
        if not BOOK.fullmatch(book) or not main_sha:raise ValueError("invalid canonical source")
        found.setdefault(book,{"book":book,"branch":"main","sha":main_sha})
    return [found[k] for k in sorted(found)]

def api(path,*flags):
    return json.loads(subprocess.check_output(["gh","api",*flags,"repos/"+REPO+"/"+path],text=True))

@functools.lru_cache(maxsize=512)
def tree(sha,recursive=False):
    if not SHA.fullmatch(sha):raise ValueError("invalid tree identity")
    d=api("git/trees/"+sha+("?recursive=1" if recursive else ""))
    if not isinstance(d.get("tree"),list):raise ValueError("invalid tree response")
    return d

def authored_paths(paths):
    # A planned README alone is not an authored book. Recognize legacy main-tree
    # TeX + plan combinations as well as a standard publication manifest.
    return sorted({p.split("/")[0] for p in paths
        if re.fullmatch(BOOK.pattern+r"/main[.]tex",p)
        and any(p.split("/")[0]+"/"+m in paths for m in
          ("publication.json","chapters/manifest.yml","PLAN.md","book-plan.md"))}
        | {p.split("/")[0] for p in paths if re.fullmatch(BOOK.pattern+r"/publication[.]json",p)})

def canonical_books(main_sha):
    if not SHA.fullmatch(main_sha):raise ValueError("invalid main commit")
    root=tree(api("git/commits/"+main_sha)["tree"]["sha"])
    if root.get("truncated"):raise ValueError("truncated root tree")
    books=next((x["sha"] for x in root["tree"] if x["path"]=="books" and x["type"]=="tree"),None)
    if books is None:return []
    d=tree(books,True)
    if not d.get("truncated"):
        return authored_paths({x["path"] for x in d["tree"] if x["type"]=="blob"})
    # Large repositories may exceed the recursive tree response cap.
    d=tree(books)
    if d.get("truncated"):raise ValueError("truncated book directory")
    found=[]
    for x in d["tree"]:
        if x["type"]!="tree" or not BOOK.fullmatch(x["path"]):continue
        child=tree(x["sha"])
        if child.get("truncated"):raise ValueError("truncated manifest directory")
        paths={x["path"]+"/"+y["path"] for y in child["tree"] if y["type"]=="blob"}
        chap=next((y["sha"] for y in child["tree"] if y["path"]=="chapters" and y["type"]=="tree"),None)
        if chap:
            sub=tree(chap)
            if sub.get("truncated"):raise ValueError("truncated chapters directory")
            paths.update(x["path"]+"/chapters/"+y["path"] for y in sub["tree"] if y["type"]=="blob")
        found.extend(authored_paths(paths))
    return sorted(found)

@functools.lru_cache(maxsize=512)
def root_entries(commit):
    if not SHA.fullmatch(commit):raise ValueError("invalid commit")
    d=tree(api("git/commits/"+commit)["tree"]["sha"])
    if d.get("truncated"):raise ValueError("truncated root")
    return {x["path"]:x["sha"] for x in d["tree"]}

@functools.lru_cache(maxsize=512)
def book_entries(commit):
    root=root_entries(commit)
    if "books" not in root:return {}
    d=tree(root["books"])
    if d.get("truncated"):raise ValueError("truncated books")
    return {x["path"]:x["sha"] for x in d["tree"] if x["type"]=="tree" and BOOK.fullmatch(x["path"])}

def build_identity(commit,book):
    root=root_entries(commit)
    return (book_entries(commit).get(book),root.get("shared"),root.get("latexmkrc"))

def canonical_text(commit,path):
    r=api("contents/"+path+"?ref="+commit)
    if r.get("encoding")!="base64":raise ValueError("invalid canonical metadata")
    return base64.b64decode(r["content"]).decode("utf-8")

def latest_path_commit(main,path):
    r=api("commits?sha="+main+"&path="+path+"&per_page=1")
    if not isinstance(r,list) or not r:return None
    sha=r[0]["sha"]
    if not SHA.fullmatch(sha):raise ValueError("invalid path history")
    return sha

def choose_snapshot(book,main,receipt,shared_revs):
    identity=build_identity(main,book)
    if not identity[0]:raise ValueError("missing canonical book")
    # Imported author revisions are valid sources only if every build input
    # exactly matches the canonical main tree. This keeps old release ancestry.
    if receipt and receipt.get("tree")==identity[0]:
        source=receipt.get("commit")
        if isinstance(source,str) and SHA.fullmatch(source) and build_identity(source,book)==identity:return source
    candidates=[latest_path_commit(main,"books/"+book),*shared_revs]
    for source in dict.fromkeys(candidates):
        if source and build_identity(source,book)==identity:return source
    # Never use an author branch head whose bytes differ from main.
    return main

def canonical_sources(main):
    active=set(re.findall(r"^\| \[(UYM-[0-9]{3})\]\(books/\1/\)",canonical_text(main,"CATALOG.md"),re.M))
    if not active:raise ValueError("missing active registry")
    manifest=json.loads(canonical_text(main,"scholar/docs/BOOK-SOURCE-IMPORT.json"))
    receipts={x["book_id"]:x for x in manifest["sources"]}
    if len(receipts)!=len(manifest["sources"]):raise ValueError("duplicate source receipts")
    shared_revs=[latest_path_commit(main,p) for p in ("shared","latexmkrc")]
    return [{"book":book,"branch":"main","sha":choose_snapshot(book,main,receipts.get(book),shared_revs)}
            for book in canonical_books(main) if book in active]

def main():
    main_sha=api("branches/main")["commit"]["sha"]
    print(json.dumps({"include":canonical_sources(main_sha)},ensure_ascii=False,separators=(",",":")))

if __name__=="__main__":main()
