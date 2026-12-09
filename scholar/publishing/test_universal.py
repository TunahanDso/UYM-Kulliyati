import json, tempfile, unittest
from pathlib import Path
from preview_catalog import inspect,plan
from discover_books import discover, canonical_books
from unittest.mock import patch
from manifest import build_manifest

class UniversalTests(unittest.TestCase):
    def test_discovery(self):
        refs=[{"name":n,"commit":{"sha":"a"*40}} for n in ["main","work/uym-004-embedded-architecture","work/uym008-modern-autonomy","work/uym-051-new","work/uym100-new","work/uym-999-new","work/uym-000-bad","work/uym-1000-bad","work/scholar-universal-catalog"]]
        self.assertEqual([r["book"] for r in discover(refs)],["UYM-004","UYM-008","UYM-051","UYM-100","UYM-999"])
        with self.assertRaises(ValueError): discover(refs+[{"name":"work/uym008-other","commit":{"sha":"b"*40}}])
    def test_main_manifest_only_and_authoring_precedence(self):
        refs=[{"name":"main","commit":{"sha":"a"*40}},{"name":"work/uym051-active","commit":{"sha":"b"*40}}]
        self.assertEqual(discover(refs,["UYM-051","UYM-100"]),[
            {"book":"UYM-051","branch":"work/uym051-active","sha":"b"*40},
            {"book":"UYM-100","branch":"main","sha":"a"*40}])
    @patch("discover_books.api")
    @patch("discover_books.tree")
    def test_canonical_manifest_tree_and_truncated_fallback(self,tree,api):
        api.return_value={"tree":{"sha":"b"*40}}
        root={"tree":[{"path":"books","type":"tree","sha":"c"*40}]}
        tree.side_effect=[root,{"tree":[{"path":"UYM-051/publication.json","type":"blob"},{"path":"UYM-001/main.tex","type":"blob"},{"path":"UYM-000/publication.json","type":"blob"}]}]
        self.assertEqual(canonical_books("a"*40),["UYM-051"])
        tree.side_effect=[root,{"tree":[],"truncated":True},{"tree":[{"path":"UYM-999","type":"tree","sha":"d"*40}]},{"tree":[{"path":"publication.json","type":"blob"}]}]
        self.assertEqual(canonical_books("a"*40),["UYM-999"])
    def test_future_manifest_and_legacy_formats(self):
        for book in ["UYM-008","UYM-051","UYM-100","UYM-999"]:
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp);(p/"chapters").mkdir()
                rows=[{"number":1,"title":"Intro","status":"draft"},{"number":2,"title":"Next","status":"planned"}]
                (p/"publication.json").write_text(json.dumps({"schema_version":1,"book_id":book,"title":"A new book","chapters":rows}))
                (p/"main.tex").write_text(r"\input{chapters/01-intro}")
                (p/"chapters/01-intro.tex").write_text("Text "*100)
                self.assertEqual(inspect(book,p)["included_chapters"],1)
                (p/"main.tex").write_text(r"%\input{chapters/01-intro}")
                self.assertEqual(inspect(book,p)["included_chapters"],0)
                (p/"publication.json").unlink()
                (p/"README.md").write_text("# "+book+" — A new book\n")
                (p/"book-plan.md").write_text("| I | 1 | Intro | İlk taslak |\n| I | 2 | Next | Planlandı |\n")
                self.assertEqual(plan(book,p)[1][0],(1,"Intro","draft"))
                (p/"book-plan.md").unlink()
                (p/"PLAN.md").write_text("| 01 | Intro | Taslak |\n| 02 | Next | Planlandı |\n")
                self.assertEqual(plan(book,p)[1][1],(2,"Next","planned"))
                (p/"PLAN.md").unlink()
                (p/"chapters/manifest.yml").write_text("book: "+book+"\nchapters:\n - number: 1\n   title: Intro\n   status: draft\n")
                self.assertEqual(plan(book,p)[1],[(1,"Intro","draft")])
                pdf=p/"test.pdf";pdf.write_bytes(b"%PDF-1.4\n%%EOF\n")
                self.assertTrue(build_manifest(book,"0.1.1","Test",pdf,"a"*40)["artifact"]["key"].startswith("books/"+book+"/"))
    def test_invalid_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/"README.md").write_text("# UYM-051 — Test\n");(p/"PLAN.md").write_text("| 2 | Skipped | Taslak |\n")
            with self.assertRaises(ValueError):plan("UYM-051",p)
if __name__=="__main__":unittest.main()
