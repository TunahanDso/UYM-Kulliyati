"""Discover authoring branches and standard manifests in the canonical source tree.
Legacy work/uym-NNN-slug or work/uymNNN-slug branches remain supported.
A unique authoring branch takes precedence over the main-tree baseline.
"""
import json, re, subprocess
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

def tree(sha,recursive=False):
    if not SHA.fullmatch(sha):raise ValueError("invalid tree identity")
    d=api("git/trees/"+sha+("?recursive=1" if recursive else ""))
    if not isinstance(d.get("tree"),list):raise ValueError("invalid tree response")
    return d

def canonical_books(main_sha):
    if not SHA.fullmatch(main_sha):raise ValueError("invalid main commit")
    root=tree(api("git/commits/"+main_sha)["tree"]["sha"])
    if root.get("truncated"):raise ValueError("truncated root tree")
    books=next((x["sha"] for x in root["tree"] if x["path"]=="books" and x["type"]=="tree"),None)
    if books is None:return []
    d=tree(books,True)
    if not d.get("truncated"):
        return sorted({x["path"].split("/")[0] for x in d["tree"] if x["type"]=="blob" and re.fullmatch(BOOK.pattern+r"/publication[.]json",x["path"])})
    # Large repositories may exceed the recursive tree response cap.
    d=tree(books)
    if d.get("truncated"):raise ValueError("truncated book directory")
    found=[]
    for x in d["tree"]:
        if x["type"]!="tree" or not BOOK.fullmatch(x["path"]):continue
        child=tree(x["sha"])
        if child.get("truncated"):raise ValueError("truncated manifest directory")
        if any(y["path"]=="publication.json" and y["type"]=="blob" for y in child["tree"]):found.append(x["path"])
    return sorted(found)

def main():
    pages=api("branches?per_page=100","--paginate","--slurp")
    refs=[item for page in pages for item in page]
    main_sha=next((x["commit"]["sha"] for x in refs if x["name"]=="main"),None)
    if main_sha is None:raise ValueError("canonical main branch missing")
    print(json.dumps({"include":discover(refs,canonical_books(main_sha))},ensure_ascii=False,separators=(",",":")))

if __name__=="__main__":main()
