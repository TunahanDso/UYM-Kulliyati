"""Canonical source selection: exact book and common build input identities."""
import unittest
from unittest.mock import patch
from discover_books import choose_snapshot,authored_paths
class CanonicalSnapshotTests(unittest.TestCase):
    def test_imported_identity(self):
        old="a"*40;main="b"*40
        with patch("discover_books.build_identity",return_value=("tree","shared","latex")),patch("discover_books.latest_path_commit") as history:
            self.assertEqual(choose_snapshot("UYM-004",main,{"tree":"tree","commit":old},[]),old)
            history.assert_not_called()
    def test_changed_main_not_stale_author(self):
        old="a"*40;main="b"*40;new="c"*40
        with patch("discover_books.build_identity",side_effect=lambda s,b:("old" if s==old else "new","shared","latex")),patch("discover_books.latest_path_commit",return_value=new):
            self.assertEqual(choose_snapshot("UYM-004",main,{"tree":"old","commit":old},[]),new)
    def test_shared_change_rebuild(self):
        main="b"*40;old="a"*40;new="c"*40
        with patch("discover_books.build_identity",side_effect=lambda s,b:("tree","old" if s==old else "new","latex")),patch("discover_books.latest_path_commit",return_value=old):
            self.assertEqual(choose_snapshot("UYM-004",main,{"tree":"tree","commit":old},[new]),new)
    def test_plan_only_not_authored(self):
        self.assertEqual(authored_paths({"UYM-051/README.md","UYM-011/main.tex","UYM-011/book-plan.md"}),["UYM-011"])
if __name__=="__main__":unittest.main()
