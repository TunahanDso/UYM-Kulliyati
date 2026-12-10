import tempfile
import unittest
import zipfile
from pathlib import Path
from build_living_package import canonical,digest
from living_release_alignment import candidate_alignment,compare,active_identity

class ReleaseAlignmentTests(unittest.TestCase):
 def test_real_format_mismatch_and_exact_match(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/"candidate.zip";raw=b"example";h=digest(raw)
   m={"schema_version":1,"book_id":"UYM-008","version":"0.1.1","source_commit":"a"*40,"pdf_sha256":"b"*64,"elements":[],"assets":[{"sha256":h,"bytes":len(raw)}]}
   r={"state":"release_candidate_not_staged","deployment_authorized":False,"book":"UYM-008","version":m["version"],"source_commit":m["source_commit"],"pdf_sha256":m["pdf_sha256"],"manifest_sha256":digest(canonical(m)),"elements":0,"assets":1,"blob_bytes":len(raw)}
   def archive(extra=None):
    with zipfile.ZipFile(p,"w") as z:
     z.writestr("manifest.json",canonical(m));z.writestr("candidate-receipt.json",canonical(r));z.writestr("blobs/"+h,raw)
     if extra:z.writestr(extra,b"x")
    return {"digest":"sha256:"+digest(p.read_bytes())}
   row={"book_id":"UYM-008","version":"0.1.2","source_commit":"c"*40,"sha256":"d"*64,"active":True}
   result=candidate_alignment(p,archive(),row)
   self.assertEqual(result["state"],"blocked_release_mismatch")
   self.assertEqual(result["different_fields"],["version","source_commit","pdf_sha256"])
   row.update(version=m["version"],source_commit=m["source_commit"],sha256=m["pdf_sha256"])
   result=candidate_alignment(p,archive(),row)
   self.assertEqual(result["state"],"identity_match_only")
   self.assertFalse(result["deployment_authorized"])
   with self.assertRaisesRegex(ValueError,"unexpected candidate member"):candidate_alignment(p,archive("../bad"),row)
   m["qa_only"]=True;r["manifest_sha256"]=digest(canonical(m))
   with self.assertRaisesRegex(ValueError,"invalid candidate"):candidate_alignment(p,archive(),row)
 def test_inactive_release(self):
  with self.assertRaisesRegex(ValueError,"inactive"):active_identity({"active":False})
if __name__=="__main__":unittest.main()
