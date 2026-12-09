"""Offline publisher contracts: no R2, database, or secrets."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import auto_preview as p

class PublisherTests(unittest.TestCase):
    def candidate(self, folder, book="UYM-999"):
        pdf=b"%PDF-1.4\n%%EOF\n"
        (folder/"book.pdf").write_bytes(pdf)
        d={"schema_version":1,"book_id":book,"title":"Future volume","source_commit":"a"*40,
           "edition":"preview","total_chapters":2,"draft_chapters":1,"included_chapters":1,
           "chapters":[{"number":1,"title":"Introduction","status":"draft","included":True},
                       {"number":2,"title":"Next","status":"planned","included":False}],
           "artifact":{"sha256":hashlib.sha256(pdf).hexdigest(),"bytes":len(pdf),"pages":2}}
        (folder/"catalog.json").write_text(json.dumps(d))
        return d

    @patch.object(p,"verify_pdf",return_value=2)
    def test_universal_candidate(self, _):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for book in ("UYM-008","UYM-051","UYM-100","UYM-999"):
                self.candidate(folder,book)
                d,m,pages=p.validate_candidate(book,"a"*40,"0.1.999",folder)
                self.assertEqual(m["book_id"],book)
                self.assertEqual(m["title"],"Future volume")
                self.assertEqual(pages,2)

    @patch.object(p,"verify_pdf",return_value=2)
    def test_tamper_and_wrong_identity(self, _):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp); d=self.candidate(folder)
            for key,value in (("source_commit","b"*40),("included_chapters",2),("title"," "),("artifact",{})):
                changed={**d,key:value}
                (folder/"catalog.json").write_text(json.dumps(changed))
                with self.assertRaises(ValueError):
                    p.validate_candidate("UYM-999","a"*40,"0.1.999",folder)

    @patch.object(p,"upload_verified")
    @patch.object(p,"request")
    @patch.object(p,"snapshot",return_value=(None,{"version":"1.0.0","source_commit":"b"*40}))
    @patch.object(p,"verify_pdf",return_value=2)
    def test_final_preserved(self, _, snapshot, request, upload):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp);self.candidate(folder)
            with patch.dict(p.os.environ,{"SCHOLAR_R2_BUCKET":p.BUCKET,"SCHOLAR_R2_ENDPOINT":p.ENDPOINT}):
                p.publish("UYM-999","a"*40,"0.1.999",folder)
            request.assert_not_called();upload.assert_not_called()

if __name__=="__main__":unittest.main()
