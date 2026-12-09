import unittest
from incremental_plan import select

def item(n,sha="a"):
    return {"book":f"UYM-{n:03d}","branch":f"work/uym{n:03d}-new","sha":sha*40}
def cat(n,sha="a",version="0.1.1",**kw):
    return {"book_id":f"UYM-{n:03d}","source_commit":sha*40,"preview_source_commit":sha*40 if version else None,"preview_version":version,**kw}
def rel(n,sha="a",version="0.1.1"):
    return {"book_id":f"UYM-{n:03d}","source_commit":sha*40,"version":version}

class IncrementalTests(unittest.TestCase):
    def test_new_changed_final_and_unchanged(self):
        items=[item(4),item(5,"b"),item(6),item(8),item(51),item(100),item(999)]
        c=[cat(4),cat(5),cat(6),cat(100,version=None,chapters=[{"included":False}])]
        a=[rel(4),rel(5),rel(6,version="1.0.0")]
        plan=select(items,c,a)
        self.assertEqual([x["book"] for x in plan["include"]],["UYM-005","UYM-008","UYM-051","UYM-999"])
        self.assertEqual([x["reason"] for x in plan["skipped"]],["unchanged_preview","final_preserved","unchanged_plan"])
    def test_partial_catalog_update_is_not_checkpoint(self):
        self.assertEqual(select([item(4)],[cat(4)],[rel(4,"b")])["include"],[item(4)])
        self.assertEqual(select([item(4)],[cat(4)],[])["include"],[item(4)])
        self.assertEqual(select([item(4)],[cat(4,version=None,chapters=[{"included":True}])],[])["include"],[item(4)])
    def test_full_capacity(self):
        items=[item(n) for n in range(1,1000)]
        self.assertEqual(len(select(items,[],[])["include"]),999)
        self.assertEqual(len(select(items,[cat(n) for n in range(1,1000)],[rel(n) for n in range(1,1000)])["skipped"]),999)
    def test_duplicate_or_unknown_snapshot_fails_closed(self):
        for items,c,r in [([item(4),item(4)],[],[]),([item(4)],[cat(4),cat(4)],[]),([item(4)],[],[rel(5)])]:
            with self.assertRaises(ValueError):select(items,c,r)

if __name__=="__main__":unittest.main()
