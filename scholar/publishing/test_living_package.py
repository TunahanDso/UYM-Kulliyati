import unittest
import tempfile
import subprocess
import json
from pathlib import Path
from build_living_package import build,digest
from discover_living_materials import discover
class PackageTest(unittest.TestCase):
 def test_exact_source_and_pdf_identity(self):
  with tempfile.TemporaryDirectory() as root:
   root=Path(root);repo=root/"repo";repo.mkdir()
   def git(*a):return subprocess.check_output(["git","-C",str(repo),*a],stderr=subprocess.DEVNULL)
   git("init");git("config","user.email","test@example.invalid");git("config","user.name","test")
   folder=repo/"books/UYM-001";folder.mkdir(parents=True)
   tex="Toplam güç ihtiyacı:\n\n\\begin{equation}\nP=\\sum_{i=1}^{n}P_i\n\\end{equation}\n"
   (folder/"main.tex").write_text(tex)
   (folder/"lab.py").write_text("print(1)\n")
   git("add",".");git("commit","-m","test");commit=git("rev-parse","HEAD").decode().strip()
   pdf=root/"book.pdf";pdf.write_bytes(b"%PDF-1.7\nfixture only\n%%EOF\n")
   ph=digest(pdf.read_bytes());receipt={"state":"verified_candidate","book":"UYM-001","source":commit,"pages":1,"artifact":{"sha256":ph,"bytes":pdf.stat().st_size}}
   candidates=discover(repo,"UYM-001",commit)["candidates"]
   self.assertEqual(len(candidates),1)
   self.assertEqual(candidates[0]["context_candidate"],"Toplam güç ihtiyacı:")
   m={"schema_version":1,"state":"approved","book_id":"UYM-001","source_commit":commit,"pdf_sha256":ph,"assets":[{"id":"lab","role":"experiment","path":"lab.py","sha256":digest((folder/"lab.py").read_bytes())}],"elements":[{"id":"eq-power","kind":"formula","page":1,"rect":[.2,.3,.6,.08],"title":"Güç bütçesi","description":"Toplam güç ihtiyacı","source":candidates[0]["source"]}]}
   with self.assertRaisesRegex(ValueError,"approved mapping"):build(repo,"UYM-001","0.1.1",pdf,receipt,{**m,"state":"review_required"},root/"unapproved")
   out=root/"out";built=build(repo,"UYM-001","0.1.1",pdf,receipt,m,out)
   self.assertEqual(built["elements"][0]["latex"],"P=\\sum_{i=1}^{n}P_i")
   self.assertTrue((out/"editorial-source.tar").exists())
   self.assertTrue((out/"blobs"/built["assets"][0]["sha256"]).exists())
   m["elements"][0]["source"]["sha256"]="0"*64
   with self.assertRaisesRegex(ValueError,"excerpt digest"):build(repo,"UYM-001","0.1.1",pdf,receipt,m,root/"wrong")
   m["pdf_sha256"]="1"*64
   with self.assertRaisesRegex(ValueError,"exact release"):build(repo,"UYM-001","0.1.1",pdf,receipt,m,root/"wrong2")

   # A source-complete native page uses exact source text and all mapped materials.
   m["pdf_sha256"]=ph;m["elements"][0]["source"]=discover(repo,"UYM-001",commit)["candidates"][0]["source"]
   prose={"file":"main.tex","start":1,"end":1,"sha256":digest("Toplam güç ihtiyacı:\n".encode())}
   m["reading_pages"]=[{"page":1,"coverage":"complete_reviewed","blocks":[{"kind":"paragraph","text":"Toplam güç ihtiyacı:","source":prose},{"kind":"material","element_id":"eq-power"}]}]
   native=build(repo,"UYM-001","0.1.1",pdf,receipt,m,root/"native")
   self.assertEqual(native["reading_pages"][0]["blocks"][0]["text"],"Toplam güç ihtiyacı:")
   m["reading_pages"][0]["blocks"][0]["text"]="Changed"
   with self.assertRaisesRegex(ValueError,"text differs"):build(repo,"UYM-001","0.1.1",pdf,receipt,m,root/"wrong3")
   m["reading_pages"][0]["blocks"][0]["text"]="Toplam güç ihtiyacı:"
   m["reading_pages"][0]["blocks"].pop()
   with self.assertRaisesRegex(ValueError,"omits"):build(repo,"UYM-001","0.1.1",pdf,receipt,m,root/"wrong4")

if __name__=="__main__":unittest.main()
