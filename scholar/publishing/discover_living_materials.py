"""Inventory actual LaTeX fragments for editorial mapping, without claiming PDF locations.
This is a conservative candidate finder, not a TeX interpreter or publishing step.
Use the compiler / reviewed mapping to bind each element to a verified PDF.
"""
import argparse
import json
from pathlib import Path
import re
from build_living_package import BOOK, COMMIT, tracked, read_source, digest, require, git

ENV=re.compile(r"\\begin\{(equation\*?|displaymath|figure\*?|(?:definition|principle|intuition|warning|field|example|worked|solution|uym)box)\}")
def discover(repo,book,commit):
    require(BOOK.fullmatch(book) and COMMIT.fullmatch(commit),"invalid source identity")
    require(git(repo,"rev-parse",commit+"^{commit}").decode().strip()==commit,"invalid source commit")
    files=tracked(repo,commit,book);out=[]
    for path in sorted(p for p in files if p.endswith(".tex") and (p=="main.tex" or p.startswith("chapters/"))):
        raw=read_source(repo,commit,book,files,path).decode("utf-8")
        for m in ENV.finditer(raw):
            env=m.group(1)
            start=raw.rfind("\n",0,m.start())+1
            if raw[start:m.start()].strip():continue
            end_match=re.search(r"\\end\{"+re.escape(env)+r"\}",raw[m.end():])
            if not end_match:continue
            end=raw.find("\n",m.end()+end_match.end())
            if end<0:end=len(raw)
            else:end+=1
            fragment=raw[start:end]
            if len(fragment)>100000:continue
            kind="formula" if env.startswith("equation") or env=="displaymath" else "figure" if env.startswith("figure") else "box"
            if kind=="figure":
                caption=re.search(r"\\caption\{([^{}\n]+)\}",fragment)
                context=caption.group(1) if caption else ""
            else:
                before=raw[max(0,start-900):start].strip()
                paragraphs=re.split(r"\n\s*\n",before)
                context=" ".join(paragraphs[-1].split()) if paragraphs else ""
                if "\\" in context or len(context)>200:context=""
            a=raw.count("\n",0,start)+1;b=a+len(fragment.splitlines())-1
            out.append({"kind":kind,"environment":env,"context_candidate":context,"source":{"file":path,"start":a,"end":b,"sha256":digest(fragment.encode())}})
    return {"schema_version":1,"book_id":book,"source_commit":commit,"state":"unmapped_candidates","candidates":out}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("repo","book","commit","out"):p.add_argument("--"+k,required=True)
    a=p.parse_args()
    Path(a.out).write_text(json.dumps(discover(Path(a.repo),a.book,a.commit),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()
