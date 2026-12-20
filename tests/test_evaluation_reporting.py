import sys, pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))

import unittest
from recommendation_engine.evaluation import (precision_at_k, recall_at_k, hit_rate,
    reciprocal_rank, average_precision, ndcg_at_k, coverage, rmse, mae,
    holdout_split, evaluate_rankings, intra_list_diversity)
from recommendation_engine.reporting import catalog_report, user_report, to_markdown, to_json
from recommendation_engine.demo_data import build_demo_store
from recommendation_engine.explain import explain_recommendation
class TestMetrics(unittest.TestCase):
    def test_precision(self): self.assertAlmostEqual(precision_at_k(["a","b","c"],["a","c"],3),2/3)
    def test_recall(self): self.assertAlmostEqual(recall_at_k(["a","b"],["a","c"],2),0.5)
    def test_hit_rate(self): self.assertEqual(hit_rate(["x"],["a"],1),0.0)
    def test_reciprocal_rank(self): self.assertAlmostEqual(reciprocal_rank(["x","a"],["a"]),0.5)
    def test_average_precision_perfect(self): self.assertAlmostEqual(average_precision(["a","b"],["a","b"]),1.0)
    def test_ndcg_perfect(self): self.assertAlmostEqual(ndcg_at_k(["a","b"],["a","b"],2),1.0)
    def test_ndcg_zero(self): self.assertEqual(ndcg_at_k(["x"],["a"],1),0.0)
    def test_coverage(self): self.assertAlmostEqual(coverage([["a","b"],["b","c"]],6),0.5)
    def test_rmse_mae(self):
        self.assertAlmostEqual(mae([(5,4),(3,3)]),0.5); self.assertGreater(rmse([(5,4)]),0)
    def test_holdout(self):
        store=build_demo_store(); held=holdout_split(store); self.assertTrue(held)
    def test_evaluate_rankings_keys(self):
        m=evaluate_rankings({"u":["a"]},{ "u":["a"]},k=1)
        self.assertEqual(m["hit_rate"],1.0); self.assertIn("ndcg_at_k",m)
    def test_diversity_range(self):
        store=build_demo_store(); d=intra_list_diversity(store,["film-01","book-01","music-01"])
        self.assertTrue(0<=d<=1)
class TestReporting(unittest.TestCase):
    def setUp(self): self.store=build_demo_store()
    def test_catalog_report(self):
        r=catalog_report(self.store); self.assertIn("items_by_category",r); self.assertGreater(r["items"],10)
    def test_user_report(self):
        r=user_report(self.store,"user-01"); self.assertEqual(r["user_id"],"user-01")
    def test_markdown(self): self.assertIn("# Title",to_markdown("Title",{"a":1}))
    def test_json(self): self.assertIn('"a": 1',to_json({"a":1}))
    def test_explanation_reasons(self):
        e=explain_recommendation(self.store,"user-new","film-01",{"content":0.5})
        self.assertTrue(e.reasons); self.assertIn("film-01",e.item_id)
if __name__=="__main__": unittest.main()
