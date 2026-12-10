"""Capture generated data separately from immutable authored source.
No numerical correctness or editorial approval is implied."""
import re
from build_living_package import digest,git,require,tracked,read_source,relative
MAX_DATA=16*1024*1024
MAX_TOTAL=64*1024*1024
ALLOWED=re.compile(r"(?:simulations/data|figures/generated)/[A-Za-z0-9_.-]+\.csv")
def allowed(path):
    return isinstance(path,str) and ALLOWED.fullmatch(path) is not None
def capture(repo,book,source):
    require(git(repo,"rev-parse","HEAD").decode().strip()==source,"wrong checkout")
    files=tracked(repo,source,book)
    root=(repo/"books"/book).resolve()
    prefix="books/"+book+"/"
    changed=set()
    for value in git(repo,"diff","--name-only","-z",source,"--").split(b"\0"):
        if not value:continue
        name=value.decode()
        require(name.startswith(prefix) and allowed(name[len(prefix):]),"modified tracked source: "+name)
        changed.add(name[len(prefix):])
    for folder in ("simulations/data","figures/generated"):
        directory=root/folder
        if not directory.exists():continue
        require(not directory.is_symlink() and directory.resolve().is_relative_to(root),"invalid output directory")
        for path in directory.glob("*.csv"):
            rel=path.relative_to(root).as_posix()
            if rel not in files:changed.add(rel)
    result=[];total=0
    for rel in sorted(changed):
        require(allowed(rel),"invalid generated data path")
        path=root/relative(rel)
        require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root),"invalid generated data file")
        size=path.stat().st_size
        require(0<size<=MAX_DATA,"generated data size")
        data=path.read_bytes();total+=len(data)
        require(total<=MAX_TOTAL,"generated data total")
        old=digest(read_source(repo,source,book,files,rel)) if rel in files else None
        new=digest(data)
        if old==new:continue
        result.append({"path":rel,"sha256":new,"bytes":len(data),"source_sha256":old,"media_type":"text/csv","review":"required"})
    return result
def export_data(repo,book,source,records,out):
    require(capture(repo,book,source)==records,"generated data changed after mapping")
    root=repo/"books"/book
    if not records:return
    out.mkdir(parents=True,exist_ok=True)
    for a in records:
        raw=(root/a["path"]).read_bytes()
        require(digest(raw)==a["sha256"] and len(raw)==a["bytes"],"generated file changed")
        target=out/(a["sha256"]+".csv")
        if not target.exists():target.write_bytes(raw)
