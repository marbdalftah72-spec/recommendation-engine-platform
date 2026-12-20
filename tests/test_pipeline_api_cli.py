import sys, pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))

import unittest, io, json
from contextlib import redirect_stdout
from recommendation_engine import RecommendationAPI, build_demo_store
from recommendation_engine.pipeline import RecommendationPipeline, STRATEGIES
from recommendation_engine.cli import main
from recommendation_engine.errors import NotFoundError
class TestPipeline(unittest.TestCase):
    def setUp(self): self.store=build_demo_store(); self.pipe=RecommendationPipeline(self.store)
    def test_recommend_default(self):
        recs=self.pipe.recommend("user-01",5); self.assertEqual(len(recs),5)
        self.assertEqual([r.rank for r in recs],[1,2,3,4,5])
    def test_recommend_excludes_seen(self):
        recs=self.pipe.recommend("user-01",10)
        self.assertTrue({r.item_id for r in recs}.isdisjoint(self.store.seen_items("user-01")))
    def test_all_strategies(self):
        for strategy in STRATEGIES:
            recs=self.pipe.recommend("user-02",4,strategy=strategy)
            self.assertTrue(recs,strategy)
    def test_category_filter(self):
        recs=self.pipe.recommend("user-01",4,category="book")
        self.assertTrue(all(r.category=="book" for r in recs))
    def test_cold_user_gets_recommendations(self):
        recs=self.pipe.recommend("user-new",5); self.assertEqual(len(recs),5)
    def test_bad_strategy(self):
        with self.assertRaises(ValueError): self.pipe.recommend("user-01",3,strategy="magic")
    def test_unknown_user(self):
        with self.assertRaises(NotFoundError): self.pipe.recommend("ghost",3)
    def test_reasons_present(self):
        recs=self.pipe.recommend("user-01",3); self.assertTrue(all(r.reasons for r in recs))
    def test_similar_items(self):
        sims=self.pipe.similar_items("film-01",3); self.assertTrue(sims); self.assertIn("title",sims[0])
    def test_predict_rating_range(self):
        self.assertTrue(1<=self.pipe.predict_rating("user-01","book-01")<=5)
class TestAPI(unittest.TestCase):
    def setUp(self): self.api=RecommendationAPI(build_demo_store())
    def test_health(self): self.assertEqual(self.api.health()["status"],"ok")
    def test_create_flow(self):
        api=RecommendationAPI(); api.create_user("u1","User One",(),("sci-fi",))
        api.create_item("i1","Space Film","film",("sci-fi",)); api.create_item("i2","Cooking","book",("food",))
        api.add_rating("u1","i1",5)
        result=api.recommend("u1",1); self.assertEqual(result["recommendations"][0]["item_id"],"i2")
    def test_evaluate(self):
        m=self.api.evaluate(k=5); self.assertIn("precision_at_k",m); self.assertIn("coverage",m)
    def test_onboarding_and_trending(self):
        self.assertTrue(self.api.onboarding(5)["items"]); self.assertTrue(self.api.trending(3)["trending"])
    def test_explain(self): self.assertTrue(self.api.explain("user-01","film-06")["reasons"])
    def test_configure(self):
        cfg=self.api.configure(content_weight=0.9); self.assertEqual(cfg["content_weight"],0.9)
    def test_markdown_report(self): self.assertIn("Catalog",self.api.markdown_report())
class TestCLI(unittest.TestCase):
    def run_cli(self,args):
        buf=io.StringIO()
        with redirect_stdout(buf): code=main(args)
        return code,buf.getvalue()
    def test_demo(self):
        code,out=self.run_cli(["demo"]); self.assertEqual(code,0); self.assertIn("score=",out)
    def test_recommend_json(self):
        code,out=self.run_cli(["recommend","--user","user-01","--k","3"])
        self.assertEqual(code,0); self.assertEqual(len(json.loads(out)["recommendations"]),3)
    def test_evaluate_cli(self):
        code,out=self.run_cli(["evaluate","--k","5"]); self.assertEqual(code,0); self.assertIn("ndcg_at_k",out)
    def test_report_markdown_cli(self):
        code,out=self.run_cli(["report","--format","markdown"]); self.assertIn("# Catalog Report",out)
    def test_similar_cli(self):
        code,out=self.run_cli(["similar","--item","film-01","--k","2"]); self.assertEqual(code,0)
if __name__=="__main__": unittest.main()
