import sys, pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))

import unittest, tempfile, pathlib
from recommendation_engine.store import DataStore
from recommendation_engine.models import User, Item, Rating, Event
from recommendation_engine.errors import DuplicateError, NotFoundError
from recommendation_engine.demo_data import build_demo_store
def small():
    s=DataStore(); s.add_user(User("u1")); s.add_user(User("u2"))
    s.add_item(Item("i1","One","film",("x",))); s.add_item(Item("i2","Two","book",("y",)))
    return s
class TestStore(unittest.TestCase):
    def test_add_and_get(self):
        s=small(); self.assertEqual(s.get_item("i1").title,"One")
    def test_duplicate_user(self):
        s=small()
        with self.assertRaises(DuplicateError): s.add_user(User("u1"))
    def test_not_found(self):
        s=small()
        with self.assertRaises(NotFoundError): s.get_user("nope")
    def test_rating_replace(self):
        s=small(); s.add_rating(Rating("u1","i1",3)); s.add_rating(Rating("u1","i1",5))
        self.assertEqual(len(s.ratings),1); self.assertEqual(s.user_rating_map("u1")["i1"],5.0)
    def test_rating_unknown_item(self):
        s=small()
        with self.assertRaises(NotFoundError): s.add_rating(Rating("u1","zz",3))
    def test_seen_items(self):
        s=small(); s.add_rating(Rating("u1","i1",4)); s.add_event(Event("u1","i2","complete"))
        self.assertEqual(s.seen_items("u1"),{"i1","i2"})
    def test_remove_user_cascades(self):
        s=small(); s.add_rating(Rating("u1","i1",4)); s.remove_user("u1"); self.assertEqual(s.ratings,[])
    def test_stats(self):
        s=small(); s.add_rating(Rating("u1","i1",4)); st=s.stats()
        self.assertEqual(st["users"],2); self.assertAlmostEqual(st["mean_rating"],4.0)
    def test_categories(self): self.assertEqual(small().categories(),["book","film"])
    def test_persistence_roundtrip(self):
        s=build_demo_store()
        with tempfile.TemporaryDirectory() as d:
            path=str(pathlib.Path(d)/"data.json"); s.save(path)
            loaded=DataStore.load(path); self.assertEqual(loaded.stats(),s.stats())
    def test_demo_deterministic(self):
        a,b=build_demo_store(),build_demo_store(); self.assertEqual(a.stats(),b.stats())
    def test_demo_has_cold_user(self):
        s=build_demo_store(); self.assertEqual(s.ratings_for_user("user-new"),[])
if __name__=="__main__": unittest.main()
