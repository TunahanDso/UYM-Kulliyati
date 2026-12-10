"""Unprivileged build-only simulation preparation.
New books may declare a publication-build.json with {"schema_version":1,"scripts":[...]}.
Legacy books run their Python/JS lab generators only if referenced CSV data is absent.
Never run in a job holding publication credentials.
"""
import json, os, re, subprocess, sys
from pathlib import Path
SCRIPT=re.compile(r"simulations/(?:python/[A-Za-z0-9_-]+\.py|javascript/[A-Za-z0-9_-]+\.(?:js|cjs|mjs))")
def scripts_for(root):
    config=root/"publication-build.json"
    if config.exists():
        if config.is_symlink() or config.stat().st_size>16384: raise ValueError("invalid build recipe")
        d=json.loads(config.read_text(encoding="utf-8"))
        if set(d)!={"schema_version","scripts"} or d["schema_version"]!=1 or not isinstance(d["scripts"],list):
            raise ValueError("invalid recipe")
        return d["scripts"]
    # Legacy compatibility: only generate when a static CSV reference is absent.
    missing=set()
    for path in root.rglob("*.tex"):
        if path.is_symlink() or path.stat().st_size>2000000: raise ValueError("invalid TeX source")
        for name in re.findall(r"(?:[A-Za-z0-9_-]+/)+[A-Za-z0-9_.-]+\.csv",path.read_text(encoding="utf-8")):
            if not (root/name).exists():missing.add(name)
    if not missing:return []
    return sorted(str(p.relative_to(root)) for folder,glob in [("simulations/python","*.py"),("simulations/javascript","*.cjs"),("simulations/javascript","*.js"),("simulations/javascript","*.mjs")] for p in (root/folder).glob(glob))
def main():
    root=Path(sys.argv[1]).resolve();meta=json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    if not meta["included_chapters"]:return
    if any(k in os.environ for k in ["AWS_ACCESS_KEY_ID","AWS_SECRET_ACCESS_KEY","SCHOLAR_SUPABASE_PUBLISHER_KEY","ACTIONS_ID_TOKEN_REQUEST_TOKEN"]):
        raise RuntimeError("Figure generation requires an unprivileged runner")
    scripts=scripts_for(root)
    if len(scripts)>100 or len(set(scripts))!=len(scripts):raise ValueError("recipe too large or duplicate script")
    for rel in scripts:
        if not isinstance(rel,str) or not SCRIPT.fullmatch(rel):raise ValueError("invalid simulation script path")
        p=root/rel
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(root):raise ValueError("invalid simulation script")
        print("Generate",rel,flush=True)
        subprocess.run([sys.executable if p.suffix==".py" else "node",rel],cwd=root,check=True,timeout=90)
if __name__=="__main__":main()
