import unittest
import tempfile
import subprocess
import json
import zipfile
from pathlib import Path
from build_living_package import build,digest
from discover_living_materials import discover

class ReviewedAssetTests(unittest.TestCase):
 def test_generated_asset_package_and_tamper(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);repo=root/"repo";folder=repo/"books/UYM-003";folder.mkdir(parents=True)
   def git(*a):return subprocess.check_output(["git","-C",str(repo),*a],stderr=subprocess.DEVNULL)
   git("init");git("config","user.email","test@example.invalid");git("config","user.name","test")
   (folder/"main.tex").write_text("\\begin{document}\n\\begin{equation}\nP=VI\n\\end{equation}\n\\end{document}\n")
   git("add",".");git("commit","-m","fixture");source=git("rev-parse","HEAD").decode().strip()
   pdf=root/"book.pdf";pdf.write_bytes(b"%PDF-1.7\nfixture\n");sha=digest(pdf.read_bytes())
   receipt={"state":"verified_candidate","book":"UYM-003","source":source,"artifact":{"sha256":sha,"bytes":pdf.stat().st_size},"pages":1}
   identity={"schema_version":1,"state":"review_required","book_id":"UYM-003","source_commit":source,"pdf_sha256":sha}
   candidate=discover(repo,"UYM-003",source)["candidates"][0]
   e={"id":"eq-1","kind":"formula","page":1,"rect":[.1,.2,.8,.1],"title":"Güç","description":"P=VI","source":candidate["source"]}
   raw=b"t,x\n0,1\n";h=digest(raw);rel="simulations/data/result.csv"
   generated={"path":rel,"sha256":h,"bytes":len(raw),"source_sha256":None,"media_type":"text/csv","review":"required"}
   report={**identity,"pages":1,"elements":[e],"asset_candidates":[],"generated_data":[generated]}
   def archive(name,entries):
    path=root/(name+".zip")
    with zipfile.ZipFile(path,"w") as z:
     for k,v in entries.items():z.writestr(k,v if isinstance(v,bytes) else json.dumps(v))
    return {"id":1,"digest":"sha256:"+digest(path.read_bytes())}
   sel={"verification":archive("verification",{"verification.json":receipt}),"living":archive("living",{"living-review.json":report,"visuals/visual-review.json":{**identity,"items":[]},"generated-data/"+h+".csv":raw})}
   (root/"selected.json").write_text(json.dumps(sel))
   m={**identity,"state":"approved","review_archive_digest":sel["living"]["digest"],"elements":[e],"assets":[{"id":"result","role":"data","origin":"verified_build","build_kind":"data","path":rel,"sha256":h}]}
   out=root/"package";manifest=build(repo,"UYM-003","0.1.1",pdf,receipt,m,out,root)
   self.assertEqual((out/"blobs"/h).read_bytes(),raw)
   self.assertEqual(manifest["assets"][0]["provenance"]["kind"],"generated_data")
   with self.assertRaisesRegex(ValueError,"does not identify"):build(repo,"UYM-003","0.1.1",pdf,receipt,{**m,"review_archive_digest":"sha256:"+"0"*64},root/"wrong",root)
   with self.assertRaisesRegex(ValueError,"not in verified"):build(repo,"UYM-003","0.1.1",pdf,receipt,{**m,"assets":[{**m["assets"][0],"sha256":"0"*64}]},root/"wrong2",root)
   with (root/"living.zip").open("ab") as stream:stream.write(b"tamper")
   with self.assertRaisesRegex(ValueError,"archive hash"):build(repo,"UYM-003","0.1.1",pdf,receipt,m,root/"wrong3",root)

 def test_visual_bound_to_exact_source(self):
  import base64
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);repo=root/"repo";folder=repo/"books/UYM-003";folder.mkdir(parents=True)
   def git(*args):return subprocess.check_output(["git","-C",str(repo),*args],stderr=subprocess.DEVNULL)
   git("init");git("config","user.email","test@example.invalid");git("config","user.name","test")
   tex="\\begin{document}\n\\begin{figure}\n\\caption{First}\n\\end{figure}\n\\begin{figure}\n\\caption{Second}\n\\end{figure}\n\\end{document}\n"
   (folder/"main.tex").write_text(tex)
   git("add",".");git("commit","-m","fixture");source=git("rev-parse","HEAD").decode().strip()
   pdf=root/"book.pdf";pdf.write_bytes(b"%PDF-1.7\nfixture\n");sha=digest(pdf.read_bytes())
   receipt={"state":"verified_candidate","book":"UYM-003","source":source,"artifact":{"sha256":sha,"bytes":pdf.stat().st_size},"pages":1}
   identity={"schema_version":1,"state":"review_required","book_id":"UYM-003","source_commit":source,"pdf_sha256":sha}
   c=discover(repo,"UYM-003",source)["candidates"];self.assertEqual(len(c),2)
   ident="visual-"+"a"*24
   png=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRbkAAAAASUVORK5CYII=")
   vector=b"%PDF-1.7\nfixture only\n"
   visual={"id":ident,"kind":"figure","review":"required","source":c[0]["source"],"assets":[{"file":ident+".png","media_type":"image/png","sha256":digest(png),"bytes":len(png)},{"file":ident+".pdf","media_type":"application/pdf","sha256":digest(vector),"bytes":len(vector)}]}
   def archive(name,entries):
    path=root/(name+".zip")
    with zipfile.ZipFile(path,"w") as z:
     for k,val in entries.items():z.writestr(k,val if isinstance(val,bytes) else json.dumps(val))
    return {"id":1,"digest":"sha256:"+digest(path.read_bytes())}
   sel={"verification":archive("verification",{"verification.json":receipt}),"living":archive("living",{"living-review.json":{**identity,"pages":1,"elements":[],"asset_candidates":[]},"visuals/visual-review.json":{**identity,"items":[visual]},"visuals/"+ident+".png":png,"visuals/"+ident+".pdf":vector})}
   (root/"selected.json").write_text(json.dumps(sel))
   e={"id":"fig-1","kind":"figure","page":1,"rect":[.1,.2,.8,.3],"title":"First","source":c[0]["source"],"asset":"visual-preview"}
   m={**identity,"state":"approved","review_archive_digest":sel["living"]["digest"],"elements":[e],"assets":[{"id":"visual-preview","role":"figure","origin":"verified_build","build_kind":"visual","path":"visuals/"+ident+".png","sha256":digest(png)}]}
   out=root/"package";manifest=build(repo,"UYM-003","0.1.1",pdf,receipt,m,out,root)
   self.assertEqual(manifest["elements"][0]["asset_sha256"],digest(png))
   self.assertEqual((out/"blobs"/digest(png)).read_bytes(),png)
   with self.assertRaisesRegex(ValueError,"visual source does not match"):build(repo,"UYM-003","0.1.1",pdf,receipt,{**m,"elements":[{**e,"source":c[1]["source"]}]},root/"wrong",root)

if __name__=="__main__":unittest.main()
