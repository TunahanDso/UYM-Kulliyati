import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from verify_candidate_archive import verify
from preview_catalog import inspect

class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.source=self.root/"source";self.source.mkdir();(self.source/"chapters").mkdir()
        (self.source/"publication.json").write_text(json.dumps({"schema_version":1,"book_id":"UYM-051","title":"Future","chapters":[{"number":1,"title":"Intro","status":"draft"}]}))
        (self.source/"main.tex").write_text(r"\input{chapters/01-intro}")
        (self.source/"chapters/01-intro.tex").write_text("Text "*100)
        self.archive=self.root/"candidate.zip"
        self.pdf=b"%PDF-1.4\n%%EOF\n"
        self.meta={**inspect("UYM-051",self.source),"source_commit":"a"*40,"artifact":{"sha256":hashlib.sha256(self.pdf).hexdigest(),"bytes":len(self.pdf),"pages":2}}
    def pack(self,extra=None,with_pdf=True):
        with zipfile.ZipFile(self.archive,"w") as z:
            z.writestr("catalog.json",json.dumps(self.meta))
            if with_pdf:z.writestr("book.pdf",self.pdf)
            if extra:z.writestr(extra,"malicious")
        return "sha256:"+hashlib.sha256(self.archive.read_bytes()).hexdigest()
    def check(self,digest):
        return verify(self.archive,digest,"UYM-051","a"*40,"0.1.1",self.source)
    @patch("auto_preview.verify_pdf",return_value=2)
    def test_valid_and_tampered(self,_):
        self.assertEqual(self.check(self.pack())["state"],"verified_candidate")
        with self.assertRaises(ValueError):self.check("sha256:"+"0"*64)
        self.meta["title"]="Wrong title"
        with self.assertRaises(ValueError):self.check(self.pack())
    def test_path_traversal_and_missing_pdf(self):
        with self.assertRaises(ValueError):self.check(self.pack("../escape"))
        with self.assertRaises(ValueError):self.check(self.pack(with_pdf=False))
    def test_plan_only(self):
        (self.source/"main.tex").write_text("% planned")
        self.meta={**inspect("UYM-051",self.source),"source_commit":"a"*40}
        self.assertEqual(self.check(self.pack(with_pdf=False))["state"],"verified_plan")
        with self.assertRaises(ValueError):self.check(self.pack())

if __name__=="__main__":unittest.main()
