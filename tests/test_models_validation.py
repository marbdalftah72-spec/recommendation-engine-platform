import sys, pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))

import unittest
from recommendation_engine.models import User, Item, Rating, Event
from recommendation_engine.validation import validate_id, validate_rating, validate_tags, validate_k
from recommendation_engine.errors import ValidationError
from recommendation_engine.config import EngineConfig
from recommendation_engine.errors import ConfigurationError

class TestModels(unittest.TestCase):
    def test_user_defaults(self):
        u=User("u1"); self.assertEqual(u.display_name,"u1")
    def test_user_tags_normalized(self):
        u=User("u1","A",("Film",),("Sci-Fi","sci-fi")); self.assertEqual(u.preferred_tags,("sci-fi",))
    def test_bad_user_id(self):
        with self.assertRaises(ValidationError): User("bad id!")
    def test_item_tokens(self):
        i=Item("i1","Space Tale","film",("sci-fi",),"A voyage"); self.assertIn("sci-fi",i.tokens())
    def test_item_bad_quality(self):
        with self.assertRaises(ValueError): Item("i1","T",quality=9)
    def test_rating_range(self):
        self.assertEqual(Rating("u1","i1",4).value,4.0)
        with self.assertRaises(ValidationError): Rating("u1","i1",6)
    def test_event_kind(self):
        self.assertEqual(Event("u1","i1","like").kind,"like")
        with self.assertRaises(ValueError): Event("u1","i1","explode")
    def test_validate_id(self): self.assertEqual(validate_id(" abc-1 "),"abc-1")
    def test_validate_rating_bool_rejected(self):
        with self.assertRaises(ValidationError): validate_rating(True)
    def test_validate_tags_string(self): self.assertEqual(validate_tags("a, B, a"),("a","b"))
    def test_validate_k(self):
        self.assertEqual(validate_k(5),5)
        with self.assertRaises(ValidationError): validate_k(0)
    def test_item_roundtrip(self):
        i=Item("i1","T","book",("x",),"d",2020,4.0); self.assertEqual(Item.from_dict(i.to_dict()),i)
    def test_user_roundtrip(self):
        u=User("u1","A",("film",),("x",)); self.assertEqual(User.from_dict(u.to_dict()),u)
class TestConfig(unittest.TestCase):
    def test_weights_normalized(self):
        w=EngineConfig().normalized_weights(); self.assertAlmostEqual(sum(w.values()),1.0)
    def test_bad_weights(self):
        with self.assertRaises(ConfigurationError): EngineConfig(-1,0,0).validate()
    def test_bad_diversity(self):
        with self.assertRaises(ConfigurationError): EngineConfig(diversity_lambda=2).validate()
    def test_from_dict_ignores_unknown(self):
        c=EngineConfig.from_dict({"neighbors":5,"nope":1}); self.assertEqual(c.neighbors,5)
if __name__=="__main__": unittest.main()
