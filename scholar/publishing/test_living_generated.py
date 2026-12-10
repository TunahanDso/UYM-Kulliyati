import unittest
import tempfile
import subprocess
from pathlib import Path
from generated_living_data import capture,export_data
from build_living_package import digest
class GeneratedTests(unittest.TestCase):
 def test_generated_csv_is_separate_and_source_changes_fail(self):
  with tempfile.TemporaryDirectory() as d:
   repo=Path(d);root=repo/"books/UYM-003";folder=root/"simulations/data";folder.mkdir(parents=True)
   def git(*a):return subprocess.check_output(["git","-C",str(repo),*a],stderr=subprocess.DEVNULL)
   git("init");git("config","user.email","test@example.invalid");git("config","user.name","test")
   (root/"main.tex").write_text("original")
   a=folder/"old.csv";a.write_text("t,x\n0,1\n")
   git("add",".");git("commit","-m","fixture");source=git("rev-parse","HEAD").decode().strip()
   old=digest(a.read_bytes());a.write_text("t,x\n0,2\n");(folder/"new.csv").write_text("t,x\n0,3\n")
   rows=capture(repo,"UYM-003",source);self.assertEqual(len(rows),2)
   self.assertEqual(next(x for x in rows if x["path"].endswith("old.csv"))["source_sha256"],old)
   self.assertIsNone(next(x for x in rows if x["path"].endswith("new.csv"))["source_sha256"])
   out=repo/"export";export_data(repo,"UYM-003",source,rows,out);self.assertEqual(len(list(out.glob("*.csv"))),2)
   (root/"main.tex").write_text("changed")
   with self.assertRaisesRegex(ValueError,"modified tracked source"):capture(repo,"UYM-003",source)
if __name__=="__main__":unittest.main()
