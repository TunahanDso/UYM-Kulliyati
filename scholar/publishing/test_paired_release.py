import tempfile,unittest
from pathlib import Path
from build_living_package import canonical,digest
from manifest import build_manifest
from paired_release import check_pair,stage_pair
class PairTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.folder=Path(self.tmp.name)
  f=self.folder;book="UYM-008";source="a"*40;version="0.1.42"
  pdf=f/"book.pdf";pdf.write_bytes(b"%PDF-1.7\nfixture\n%%EOF\n")
  p=build_manifest(book,version,"Pilot",pdf,source)
  cat={"book_id":book,"source_commit":source,"title":"Pilot","artifact":{"sha256":p["artifact"]["sha256"],"bytes":p["artifact"]["bytes"],"pages":1}}
  (f/"catalog.json").write_bytes(canonical(cat))
  (f/"living"/"blobs").mkdir(parents=True)
  raw=b"print(1)\n";h=digest(raw);(f/"living"/"blobs"/h).write_bytes(raw)
  self.m={"schema_version":1,"book_id":book,"version":version,"source_commit":source,"pdf_sha256":p["artifact"]["sha256"],"pages":1,"elements":[],"assets":[{"sha256":h,"bytes":len(raw)}]}
  (f/"living"/"manifest.json").write_bytes(canonical(self.m))
  r={"state":"paired_candidate_not_staged","deployment_authorized":False,"book":book,"version":version,"source_commit":source,"pdf_artifact":p["artifact"],"pages":1,"catalog_sha256":digest(canonical(cat)),"living_manifest_sha256":digest(canonical(self.m)),"elements":0,"assets":1,"blob_bytes":len(raw)}
  (f/"pair-receipt.json").write_bytes(canonical(r));self.h=digest(canonical(r))
  self.active={"book_id":book,"version":"0.1.41","source_commit":"b"*40,"sha256":"c"*64,"active":True}
  self.calls=[]
 def run_stage(self,active=None,fail=False,advance=False):
  current=[dict(self.active if active is None else active)]
  def read(book):return dict(current[0])
  def pdf(*a):
   self.calls.append("pdf")
   if advance:current[0]["version"]="0.1.43"
  def living(*a):
   self.calls.append("living")
   if fail:raise RuntimeError("upload failed")
   return {"state":"package_staged_verified","release":self.m["pdf_sha256"],"manifest_sha256":digest(canonical(self.m))}
  return stage_pair(self.folder,self.h,None,read,lambda *a:True,pdf_upload=pdf,living_stage=living)
 def test_success_is_not_activation(self):
  r=self.run_stage();self.assertEqual(self.calls,["pdf","living"]);self.assertEqual(r["state"],"paired_objects_verified_not_activated");self.assertEqual(r["expected_active"],self.active)
 def test_upload_failure_leaves_activation_unrequested(self):
  with self.assertRaisesRegex(RuntimeError,"upload failed"):self.run_stage(fail=True)
  self.assertEqual(self.calls,["pdf","living"])
 def test_active_change_stops_next_stage(self):
  with self.assertRaisesRegex(ValueError,"release changed"):self.run_stage(advance=True)
  self.assertEqual(self.calls,["pdf"])
 def test_final_and_same_hash_rejected_before_upload(self):
  for active in [{**self.active,"version":"1.0.0"},{**self.active,"sha256":self.m["pdf_sha256"]}]:
   with self.assertRaises(ValueError):self.run_stage(active=active)
  self.assertEqual(self.calls,[])
 def test_tampered_pdf_fails_before_upload(self):
  (self.folder/"book.pdf").write_bytes(b"%PDF-1.7\nchanged\n%%EOF\n")
  with self.assertRaisesRegex(ValueError,"PDF identity"):self.run_stage()
  self.assertEqual(self.calls,[])
if __name__=="__main__":unittest.main()
