"""Discover authoring branches and authoring entrypoints in the canonical source tree.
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

def main():
    pages=api("branches?per_page=100","--paginate","--slurp")
    refs=[item for page in pages for item in page]
    main_sha=next((x["commit"]["sha"] for x in refs if x["name"]=="main"),None)
    if main_sha is None:raise ValueError("canonical main branch missing")
    print(json.dumps({"include":discover(refs,canonical_books(main_sha))},ensure_ascii=False,separators=(",",":")))

if __name__=="__main__":main()
