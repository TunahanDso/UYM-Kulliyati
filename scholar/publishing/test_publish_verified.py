import hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
from publish_verified import extract,activate

class PublicationGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.zip=self.root/"candidate.zip";self.receipt=self.root/"receipt.json"
        self.book="UYM-008";self.source="a"*40
        self.meta={"book_id":self.book,"source_commit":self.source,"title":"Autonomy","included_chapters":0,"chapters":[{"number":1,"title":"Intro","status":"planned","included":False}]}
    def pack(self,extra=None):
        with zipfile.ZipFile(self.zip,"w") as z:
            z.writestr("catalog.json",json.dumps(self.meta))
            if extra:z.writestr("book.pdf",extra)
        self.receipt.write_text(json.dumps({"book":self.book,"source":self.source,"state":"verified_plan","candidate_digest":"sha256:"+hashlib.sha256(self.zip.read_bytes()).hexdigest()}))
    def prepare(self):
        return extract(self.zip,self.receipt,self.book,self.source,"0.1.123",self.root/"out")
    def test_plan_prepare(self):
        self.pack();self.assertEqual(self.prepare()["state"],"verified_plan")
    def test_plan_with_pdf_rejected(self):
        self.pack(b"not a PDF")
        with self.assertRaises(ValueError):self.prepare()
    def test_tampered_archive(self):
        self.pack();self.zip.write_bytes(b"changed")
        with self.assertRaises(ValueError):self.prepare()
    @patch("publish_verified.request")
    @patch("publish_verified.snapshot",return_value=(None,{"version":"1.0.0"}))
    def test_existing_release_never_replaced_by_plan(self,snapshot,request):
        self.pack();self.prepare()
        activate(self.root/"out",self.receipt,self.book,self.source,"0.1.123")
        request.assert_not_called()
    @patch("publish_verified.request",return_value=True)
    @patch("publish_verified.snapshot")
    def test_plan_register_and_readback(self,snapshot,request):
        self.pack();self.prepare()
        snapshot.side_effect=[(None,None),({"source_commit":self.source},None)]
        activate(self.root/"out",self.receipt,self.book,self.source,"0.1.123")
        self.assertEqual(request.call_args.args[0],"rpc/scholar_editorial_set")

if __name__=="__main__":unittest.main()
