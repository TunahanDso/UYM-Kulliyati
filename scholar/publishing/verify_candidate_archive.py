"""Verify GitHub-produced preview archives in an isolated, credential-free job.

The expected book and source must come from the trusted discovery plan, not from
the archive. The archive digest must come from GitHub's artifact API.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile
import zipfile
from auto_preview import validate_candidate
from preview_catalog import inspect

LIMIT=40*1024*1024
FILES={"catalog.json":65536,"book.pdf":33554432,"frontmatter.txt":1048576,"cover-1.png":4194304,"cover-01.png":4194304,"cover-001.png":4194304}

def verify(archive,digest,book,source,version,source_folder):
    if not re.fullmatch(r"sha256:[a-f0-9]{64}",digest):raise ValueError("missing trusted archive digest")
    if archive.stat().st_size>LIMIT:raise ValueError("archive too large")
    if "sha256:"+hashlib.sha256(archive.read_bytes()).hexdigest()!=digest:raise ValueError("archive digest mismatch")
    expected=inspect(book,source_folder)
    with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        seen=set()
        for member in z.infolist():
            name=member.filename
            if name in seen or name not in FILES or member.is_dir() or member.file_size>FILES[name]:raise ValueError("unexpected archive member")
            seen.add(name)
            if name in ("catalog.json","book.pdf"):(folder/name).write_bytes(z.read(member))
        if "catalog.json" not in seen:raise ValueError("catalog missing")
        d=json.loads((folder/"catalog.json").read_text(encoding="utf-8"))
        if d.get("source_commit")!=source or any(d.get(k)!=v for k,v in expected.items()):raise ValueError("catalog differs from trusted source plan")
        if expected["included_chapters"]==0:
            if "book.pdf" in seen or "artifact" in d:raise ValueError("unexpected plan-only PDF")
            return {"state":"verified_plan","book":book,"source":source}
        if "book.pdf" not in seen:raise ValueError("PDF missing")
        _,m,pages=validate_candidate(book,source,version,folder)
        return {"state":"verified_candidate","book":book,"source":source,"artifact":m["artifact"],"pages":pages}

def main():
    p=argparse.ArgumentParser()
    for k in ("archive","digest","book","source","version","source-folder"):p.add_argument("--"+k,required=True)
    a=p.parse_args()
    result=verify(Path(a.archive),a.digest,a.book,a.source,a.version,Path(a.source_folder))
    print(json.dumps(result,ensure_ascii=False))

if __name__=="__main__":main()
