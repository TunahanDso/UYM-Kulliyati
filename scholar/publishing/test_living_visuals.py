import unittest
from render_living_visuals import visual_tex
class VisualTests(unittest.TestCase):
 def test_figure_exact_tikz_not_caption(self):
  preamble=r"\documentclass{book}\usepackage{tikz}"
  raw=r"\begin{figure}[H]\begin{tikzpicture}\draw (0,0)--(2,2);\end{tikzpicture}\caption{A diagram}\end{figure}"
  tex=visual_tex(preamble,raw,"figure")
  self.assertIn(r"\draw (0,0)--(2,2);",tex)
  self.assertNotIn(r"\caption",tex)
  self.assertIn(r"\usepackage[active,tightpage]{preview}",tex)
  with self.assertRaises(ValueError):visual_tex(preamble,r"\begin{figure}\caption{Only text}\end{figure}","figure")
 def test_box_whole_fragment(self):
  raw=r"\begin{definitionbox}{Force}An actual definition.\end{definitionbox}"
  self.assertIn(raw,visual_tex(r"\documentclass{book}",raw,"box"))
if __name__=="__main__":unittest.main()
