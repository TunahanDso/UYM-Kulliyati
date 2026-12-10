import unittest
from prepare_living_review import worksheet,decision_template,compile_decisions
class EditorialTests(unittest.TestCase):
 def setUp(self):
  sha="a"*64;self.source={"file":"main.tex","start":4,"end":6,"sha256":sha}
  r={"state":"verified_review_only","book":"UYM-003","source":"b"*40,"pdf_sha256":sha,"living_archive_digest":"sha256:"+sha}
  report={"pages":3,"elements":[{"id":"eq-a","kind":"formula","page":2,"rect":[.1,.2,.8,.1],"title":"Denklem (1.1)","description":"Power","source":self.source}],"asset_candidates":[{"id":"code-a","role":"experiment","path":"code/a.py","sha256":sha,"bytes":10}],"generated_data":[{"path":"simulations/data/a.csv","sha256":sha,"bytes":12}]}
  v={"items":[{"id":"visual-"+"c"*24,"kind":"figure","title":"System","source":self.source,"assets":[{"file":"visual-"+"c"*24+".png","media_type":"image/png","sha256":sha}]}]}
  self.w=worksheet(r,report,v);self.d=decision_template(self.w)
 def test_template_never_approves(self):
  with self.assertRaisesRegex(ValueError,"explicit"):compile_decisions(self.w,self.d)
  self.d.update(state="approved",reviewer="Editor")
  with self.assertRaisesRegex(ValueError,"empty"):compile_decisions(self.w,self.d)
 def test_selection_and_visual_geometry(self):
  self.d.update(state="approved",reviewer="Editor",formulas=[{"id":"eq-a","title":"Power balance"}],assets=[self.w["assets"][1]["id"]])
  m=compile_decisions(self.w,self.d)
  self.assertEqual(m["elements"][0]["source"],self.source)
  self.assertEqual(m["assets"][0]["origin"],"verified_build")
  self.assertEqual(len(m["assets"]),1)
  self.d["visuals"]=[{"id":self.w["visuals"][0]["id"],"page":2,"rect":[.1,.3,.8,.4],"title":"System","description":"Architecture"}]
  m=compile_decisions(self.w,self.d)
  self.assertEqual(m["elements"][1]["asset"],m["assets"][0]["id"])
  self.d["visuals"][0]["rect"]=[.9,.2,.5,.3]
  with self.assertRaisesRegex(ValueError,"coordinates"):compile_decisions(self.w,self.d)
 def test_wrong_digest_and_unknown_id(self):
  self.d.update(state="approved",reviewer="Editor",formulas=[{"id":"unknown"}])
  with self.assertRaisesRegex(ValueError,"unknown"):compile_decisions(self.w,self.d)
  self.d["worksheet_sha256"]="0"*64
  with self.assertRaisesRegex(ValueError,"worksheet digest"):compile_decisions(self.w,self.d)
if __name__=="__main__":unittest.main()
