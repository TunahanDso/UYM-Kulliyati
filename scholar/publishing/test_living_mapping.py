import unittest
import shutil
import subprocess
import tempfile
from pathlib import Path
from map_living_equations import parse_sync,choose_equation,map_book,parse_geometry
from build_living_package import digest
class MappingTests(unittest.TestCase):
 def test_poppler_malformed_text(self):
  raw=b'<html><page width="600" height="800"><word xMin="10" yMin="20" xMax="40" yMax="30">A\x01B & C</word><word xMin="500" yMin="200" xMax="520" yMax="210">(2.3)</word></page></html>'
  pages=parse_geometry(raw,1)
  self.assertEqual(pages[0][2][1][0],"(2.3)")
  with self.assertRaisesRegex(ValueError,"page count"):parse_geometry(raw,2)

 def test_parser_and_consensus(self):
  s="Output:main.pdf\nPage:2\nh:100\nv:240\nW:420\nH:60\nOutput:main.pdf\nPage:2\nh:100\nv:240\nW:420\nH:60\n"
  boxes=parse_sync(s);self.assertEqual(boxes,[(2,100,180,520,240)])
  pages=[(600,800,[]),(600,800,[("(2.3)",500,205,520,216)])]
  hit,why=choose_equation([boxes,boxes],pages);self.assertEqual(hit["number"],"(2.3)")
  self.assertLessEqual(hit["rect"][1]*800,180)
  self.assertGreaterEqual((hit["rect"][1]+hit["rect"][3])*800,240)
  self.assertIsNone(choose_equation([boxes,[]],pages)[0])
  pages[1][2].append(("(2.4)",500,225,520,236))
  self.assertIsNone(choose_equation([boxes,boxes],pages)[0])
 @unittest.skipUnless(all(shutil.which(x) for x in ("pdflatex","synctex","pdftotext")),"TeX tools required")
 def test_real_compiler_fixture(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);folder=root/"books/UYM-001";folder.mkdir(parents=True)
   def git(*args):return subprocess.check_output(["git","-C",str(root),*args],stderr=subprocess.DEVNULL)
   git("init");git("config","user.email","test@example.invalid");git("config","user.name","test")
   tex=r"""\documentclass{book}
\usepackage{amsmath}
\begin{document}
\chapter{System}
Total power:

\begin{equation}
P=\sum_{i=1}^{n}P_i
\end{equation}

Energy:

\begin{equation}
E=\int_0^T P(t)\,dt
\end{equation}
\end{document}
"""
   (folder/"main.tex").write_text(tex)
   git("add",".");git("commit","-m","test");source=git("rev-parse","HEAD").decode().strip()
   subprocess.run(["pdflatex","-synctex=1","-no-shell-escape","-interaction=nonstopmode","-halt-on-error","main.tex"],cwd=folder,check=True,stdout=subprocess.DEVNULL,timeout=30)
   pdf=folder/"main.pdf";report=map_book(root,"UYM-001",source,pdf)
   self.assertEqual(report["pdf_sha256"],digest(pdf.read_bytes()))
   self.assertEqual(report["candidate_count"],2)
   self.assertEqual([e["evidence"]["number"] for e in report["elements"]],["(1.1)","(1.2)"])
   self.assertEqual(report["state"],"review_required")
   (folder/"main.tex").write_text(tex+"\n")
   with self.assertRaisesRegex(ValueError,"modified"):map_book(root,"UYM-001",source,pdf)
if __name__=="__main__":unittest.main()
