import unittest
import tempfile
import subprocess
import json
import zipfile
from pathlib import Path
from build_living_package import digest
from discover_living_materials import discover
from verify_living_review import verify

class SidecarTests(unittest.TestCase):
 def test_bound_review_and_omitted_chapter(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);repo=root/"repo";folder=repo/"books/UYM-003";(folder/"chapters").mkdir(parents=True)
   def git(*a):return subprocess.check_output(["git","-C",str(repo),*a],stderr=subprocess.DEVNULL)
   git("init");git("config","user.email","test@example.invalid");git("config","user.name","test")
   (folder/"main.tex").write_text("\\begin{document}\n\\input{chapters/01-active}\n\\end{document}\n")
   eq="\\begin{equation}\nP=VI\n\\end{equation}\n"
   (folder/"chapters/01-active.tex").write_text(eq)
   (folder/"chapters/02-omitted.tex").write_text(eq)
   git("add",".");git("commit","-m","fixture");source=git("rev-parse","HEAD").decode().strip()
   candidates=discover(repo,"UYM-003",source)["candidates"]
   self.assertEqual(len(candidates),1)
   self.assertEqual(candidates[0]["source"]["file"],"chapters/01-active.tex")
   sha="a"*64
   identity={"schema_version":1,"state":"review_required","book_id":"UYM-003","source_commit":source,"pdf_sha256":sha}
   report={**identity,"pages":1,"elements":[{"id":"eq-1","kind":"formula","page":1,"rect":[.1,.2,.8,.1],"source":candidates[0]["source"]}],"asset_candidates":[]}
   receipt={"state":"verified_candidate","book":"UYM-003","source":source,"artifact":{"sha256":sha},"pages":1}
   def archive(name,members):
    path=root/(name+".zip")
    with zipfile.ZipFile(path,"w") as z:
     for key,val in members.items():z.writestr(key,json.dumps(val))
    return {"id":1,"digest":"sha256:"+digest(path.read_bytes())}
   sel={"verification":archive("verification",{"verification.json":receipt}),"living":archive("living",{"living-review.json":report,"visuals/visual-review.json":{**identity,"items":[]}})}
   result=verify(repo,"UYM-003",source,sel,root)
   self.assertEqual(result["state"],"verified_review_only")
   self.assertFalse(result["approval"])
   report["pdf_sha256"]="b"*64
   sel["living"]=archive("living",{"living-review.json":report,"visuals/visual-review.json":{**identity,"items":[]}})
   with self.assertRaisesRegex(ValueError,"differs"):verify(repo,"UYM-003",source,sel,root)
   report["pdf_sha256"]=sha
   sel["living"]=archive("living",{"living-review.json":report,"visuals/visual-review.json":{**identity,"items":[]},"unexpected.txt":{}})
   with self.assertRaisesRegex(ValueError,"unexpected member"):verify(repo,"UYM-003",source,sel,root)
if __name__=="__main__":unittest.main()
