import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from manifest import build_manifest


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pdf = Path(self.tmp.name) / "sample.pdf"
        self.data = b"%PDF-1.7\nsynthetic test bytes\n%%EOF\n"
        self.pdf.write_bytes(self.data)

    def make(self, **updates):
        values = dict(book="UYM-003", version="1.0.0", title="Kontrol",
                      pdf=self.pdf, source_commit="a"*40)
        values.update(updates)
        return build_manifest(**values)

    def test_hash_and_determinism(self):
        result = self.make()
        sha = hashlib.sha256(self.data).hexdigest()
        self.assertEqual(result, self.make())
        self.assertEqual(result["artifact"]["sha256"], sha)
        self.assertEqual(result["artifact"]["bytes"], len(self.data))
        self.assertEqual(result["artifact"]["key"],
                         f"books/UYM-003/1.0.0/{sha}.pdf")

    def test_book_bounds(self):
        for book in ("UYM-001","UYM-050"):
            self.assertEqual(self.make(book=book)["book_id"], book)
        for book in ("UYM-000","UYM-051","../UYM-003","UYM-003/"):
            with self.assertRaises(ValueError):
                self.make(book=book)

    def test_invalid_metadata(self):
        for changes in ({"version":"01.0.0"},{"version":"../1"},
                        {"source_commit":"main"},{"title":" "}):
            with self.assertRaises(ValueError):
                self.make(**changes)

    def test_invalid_pdf(self):
        for data in (b"not a PDF", b"%PDF-1.7\ntruncated"):
            self.pdf.write_bytes(data)
            with self.assertRaises(ValueError):
                self.make()

    def test_content_change(self):
        old = self.make()
        self.pdf.write_bytes(self.data.replace(b"synthetic",b"changed"))
        self.assertNotEqual(old["artifact"]["key"],
                            self.make()["artifact"]["key"])


if __name__ == "__main__":
    unittest.main()
