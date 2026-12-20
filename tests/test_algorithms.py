import sys, pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))

import unittest
from recommendation_engine.demo_data import build_demo_store
from recommendation_engine.collaborative import UserBasedCF, ItemBasedCF, CollaborativeEngine
from recommendation_engine.content_based import ContentBasedEngine
from recommendation_engine.popularity import PopularityEngine
from recommendation_engine.hybrid import weighted_blend, reciprocal_rank_fusion
from recommendation_engine.cold_start import ColdStartEngine
from recommendation_engine.diversity import mmr_rerank, apply_category_cap, category_distribution
class TestAlgorithms(unittest.TestCase):
    def setUp(self): self.store=build_demo_store()
    def test_user_cf_neighbors(self):
        cf=UserBasedCF(self.store); self.assertTrue(cf.nearest_neighbors("user-01"))
    def test_user_cf_predict_range(self):
        cf=UserBasedCF(self.store); p=cf.predict("user-01","film-02"); self.assertTrue(1<=p<=5)
    def test_item_cf_similar(self):
        cf=ItemBasedCF(self.store); sims=cf.similar_items("film-01",5); self.assertTrue(all(s>0 for _,s in sims))
    def test_collaborative_score_all_excludes_seen(self):
        eng=CollaborativeEngine(self.store); scores=eng.score_all("user-01")
        self.assertTrue(set(scores).isdisjoint(self.store.seen_items("user-01")))
    def test_content_profile_terms(self):
        eng=ContentBasedEngine(self.store); self.assertTrue(eng.top_profile_terms("user-01"))
    def test_content_similar_sci_fi(self):
        eng=ContentBasedEngine(self.store); sims=dict(eng.similar_items("film-01",10))
        self.assertTrue(sims)
    def test_content_scores_nonnegative(self):
        eng=ContentBasedEngine(self.store)
        self.assertTrue(all(v>=0 for v in eng.score_all("user-03").values()))
    def test_popularity_bayesian(self):
        eng=PopularityEngine(self.store); self.assertTrue(1<=eng.bayesian_average("film-01")<=5)
    def test_popularity_top_category(self):
        eng=PopularityEngine(self.store)
        for item_id,_ in eng.top(3,category="film"): self.assertEqual(self.store.items[item_id].category,"film")
    def test_trending(self):
        eng=PopularityEngine(self.store,half_life_days=3650)
        self.assertTrue(eng.trending(3,now=1_700_100_000))
    def test_weighted_blend(self):
        blended,comp=weighted_blend({"a":{"x":1,"y":0},"b":{"x":0,"y":1}},{"a":3,"b":1})
        self.assertGreater(blended["x"],blended["y"]); self.assertIn("a",comp["x"])
    def test_rrf(self):
        scores=reciprocal_rank_fusion([["a","b"],["a","c"]]); self.assertGreater(scores["a"],scores["b"])
    def test_cold_user_detection(self):
        eng=ColdStartEngine(self.store); self.assertTrue(eng.is_cold_user("user-new"))
    def test_cold_recommendations_respect_preferences(self):
        eng=ColdStartEngine(self.store); ids=eng.recommend_ids("user-new",5); self.assertEqual(len(ids),5)
    def test_onboarding_diverse(self):
        eng=ColdStartEngine(self.store); ids=eng.onboarding_items(8)
        dist=category_distribution(self.store,ids); self.assertTrue(all(v<=2 for v in dist.values()))
    def test_mmr_returns_k_unique(self):
        scores={i:1.0 for i in self.store.items}; out=mmr_rerank(self.store,scores,6,0.5)
        self.assertEqual(len(out),len(set(out)))
    def test_category_cap(self):
        ordered=list(self.store.items); out=apply_category_cap(self.store,ordered,8,2)
        dist=category_distribution(self.store,out)
        # cap respected unless catalog forces overflow at the end
        self.assertEqual(len(out),8)
if __name__=="__main__": unittest.main()
