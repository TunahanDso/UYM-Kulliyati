"""Discover UYM authoring branches without maintaining a per-book registry.
Only explicit work/uym-NNN-slug or legacy work/uymNNN-slug branches qualify.
Read-only GitHub API access; no checked-out book scripts are executed.
"""
import json, re, subprocess
BRANCH=re.compile(r"work/uym-?((?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2}))-[a-z0-9][a-z0-9-]{0,100}")
SHA=re.compile(r"[a-f0-9]{40}")
REPO="TunahanDso/UYM-Kulliyati"
def discover(refs):
    found={};conflicts=set()
    for row in refs:
        m=BRANCH.fullmatch(row["name"])
        if not m: continue
        sha=row["commit"]["sha"]
        if not SHA.fullmatch(sha): raise ValueError("invalid branch head")
        book="UYM-"+m[1]
        if book in found:
            conflicts.add(book)
        else:
            found[book]={"book":book,"branch":row["name"],"sha":sha}
    if conflicts: raise ValueError("ambiguous authoring branches: "+", ".join(sorted(conflicts)))
    return [found[k] for k in sorted(found)]
def main():
    # Paginate repository branches, including newly created branches.
    raw=subprocess.check_output(["gh","api","--paginate","--slurp","repos/"+REPO+"/branches?per_page=100"],text=True)
    refs=[item for page in json.loads(raw) for item in page]
    print(json.dumps({"include":discover(refs)},ensure_ascii=False,separators=(",",":")))
if __name__=="__main__": main()
