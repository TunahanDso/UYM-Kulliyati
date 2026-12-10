"""Prepare a release-bound review worksheet and compile explicit decisions.

No credentials or execution of source code. Review is an editorial action, not
a signature. Missing decisions are exclusions, never implicit approvals.
"""
import argparse
import io
import json
from pathlib import Path
import re
import zipfile
from build_living_package import digest,canonical,require,rect_ok,relative,tracked,source_slice
from verify_living_review import verify,json_member,LIMIT,check_archive

def load(repo,book,source,directory):
    directory=Path(directory)
    sel=directory/"selected.json"
    require(sel.is_file() and sel.stat().st_size<=8192,"missing artifact selection")
    selected=json.loads(sel.read_bytes())
    result=verify(repo,book,source,selected,directory)
    if result["state"]=="plan_only":return result,None,None
    require(result["state"]=="verified_review_only","not a verified review")
    p=directory/"living.zip"
    require(0<p.stat().st_size<=LIMIT,"invalid archive size")
    raw=p.read_bytes()
    require("sha256:"+digest(raw)==result["living_archive_digest"],"review archive changed")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        report=json_member(z,"living-review.json")
        visuals=json_member(z,"visuals/visual-review.json")
    return result,report,visuals

def unique(items):
    out={}
    for row in items:
        require(row["id"] not in out,"duplicate review identity")
        out[row["id"]]=row
    return out

def worksheet(result,report,visuals):
    if result["state"]=="plan_only":
        return {"schema_version":1,"state":"plan_only","book_id":result["book"],"source_commit":result["source"]}
    elements=[{k:e[k] for k in ("id","kind","page","rect","title","description","source")} for e in report["elements"]]
    figures=[{k:v[k] for k in ("id","kind","title","source","assets")} for v in visuals["items"]]
    assets=[{"id":a["id"],"role":a["role"],"path":a["path"],"sha256":a["sha256"],"bytes":a["bytes"],"origin":"git"} for a in report["asset_candidates"]]
    for a in report.get("generated_data",[]):
        assets.append({"id":"generated-"+digest(a["path"].encode())[:24],"role":"data","path":a["path"],"sha256":a["sha256"],"bytes":a["bytes"],"origin":"verified_build","build_kind":"data"})
    unique(elements);unique(figures);unique(assets)
    require(not set(x["id"] for x in elements).intersection(x["id"] for x in figures),"duplicate material identity")
    return {"schema_version":1,"state":"review_required","book_id":result["book"],"source_commit":result["source"],"pdf_sha256":result["pdf_sha256"],"pages":report["pages"],"review_archive_digest":result["living_archive_digest"],"formulas":elements,"visuals":figures,"assets":assets,"unmapped":report.get("unmapped",[]),"visual_failures":visuals.get("failures",[])}

def decision_template(w):
    require(w["state"]=="review_required","no review content")
    return {**{k:w[k] for k in ("schema_version","book_id","source_commit","pdf_sha256","review_archive_digest")},"worksheet_sha256":digest(canonical(w)),"state":"review_required","reviewer":"","formulas":[],"visuals":[],"assets":[]}
def compile_decisions(w,d):
    require(w["state"]=="review_required","invalid worksheet")
    for k in ("schema_version","book_id","source_commit","pdf_sha256","review_archive_digest"):
        require(d.get(k)==w[k],"decision identity differs: "+k)
    require(d.get("worksheet_sha256")==digest(canonical(w)),"worksheet digest mismatch")
    require(d.get("state")=="approved" and isinstance(d.get("reviewer"),str) and 0<len(d["reviewer"].strip())<=160,"explicit editorial decision required")
    require(set(d)==set(decision_template(w)),"unexpected decision fields")
    formulas=unique(w["formulas"]);visuals=unique(w["visuals"]);assets=unique(w["assets"])
    seen=set();out_elements=[];out_assets=[]
    for choice in d["formulas"]:
        require(isinstance(choice,dict) and set(choice)<= {"id","title","description"},"invalid formula decision")
        i=choice["id"];require(i in formulas and i not in seen,"unknown or duplicate formula decision");seen.add(i)
        row=dict(formulas[i])
        for k in ("title","description"):
            if k in choice:row[k]=choice[k]
        out_elements.append(row)
    for choice in d["visuals"]:
        require(isinstance(choice,dict) and set(choice)=={"id","page","rect","title","description"},"visual decision requires explicit page and rectangle")
        i=choice["id"];require(i in visuals and i not in seen,"unknown or duplicate visual decision");seen.add(i)
        v=visuals[i]
        require(type(choice["page"]) is int and 1<=choice["page"]<=w["pages"] and rect_ok(choice["rect"]),"invalid visual coordinates")
        images=[a for a in v["assets"] if a["media_type"]=="image/png"]
        require(len(images)==1,"missing reviewed image")
        a=images[0];aid="preview-"+i
        require(re.fullmatch(r"[A-Za-z0-9_.-]{1,100}",aid) is not None,"invalid visual id")
        out_assets.append({"id":aid,"role":"figure","origin":"verified_build","build_kind":"visual","path":"visuals/"+relative(a["file"]),"sha256":a["sha256"]})
        out_elements.append({"id":i,"kind":v["kind"],"page":choice["page"],"rect":choice["rect"],"title":choice["title"],"description":choice["description"],"source":v["source"],"asset":aid})
    asset_seen={a["id"] for a in out_assets}
    for i in d["assets"]:
        require(isinstance(i,str) and i in assets and i not in asset_seen,"unknown or duplicate asset decision");asset_seen.add(i)
        a=assets[i];out_assets.append({k:v for k,v in a.items() if k!="bytes"})
    for e in out_elements:
        require(isinstance(e["title"],str) and 0<len(e["title"].strip())<=200 and isinstance(e["description"],str) and len(e["description"])<=500,"invalid editorial title or description")
    require(out_elements or out_assets,"empty approval")
    return {**{k:w[k] for k in ("schema_version","book_id","source_commit","pdf_sha256","review_archive_digest")},"state":"approved","elements":out_elements,"assets":out_assets,"editorial_review":{"reviewer":d["reviewer"].strip(),"worksheet_sha256":d["worksheet_sha256"],"decision_sha256":digest(canonical(d))}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("repo","book","source","directory","out"):p.add_argument("--"+k,required=True)
    p.add_argument("--decisions",type=Path)
    a=p.parse_args()
    result,report,visuals=load(Path(a.repo),a.book,a.source,Path(a.directory))
    w=worksheet(result,report,visuals)
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    (out/"review-worksheet.json").write_bytes(canonical(w))
    if w["state"]=="plan_only":return
    (out/"decision-template.json").write_bytes(canonical(decision_template(w)))
    if a.decisions:
        require(a.decisions.stat().st_size<=2*1024*1024,"decision file too large")
        d=json.loads(a.decisions.read_bytes())
        (out/"approved-mapping.json").write_bytes(canonical(compile_decisions(w,d)))
    print(json.dumps({"book":a.book,"formula_candidates":len(w["formulas"]),"visual_candidates":len(w["visuals"]),"asset_candidates":len(w["assets"]),"state":"approved_mapping_created" if a.decisions else "review_required"}))
if __name__=="__main__":main()
