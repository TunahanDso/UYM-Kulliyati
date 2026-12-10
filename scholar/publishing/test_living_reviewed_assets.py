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
if __name__=="__main__":unittest.main()
