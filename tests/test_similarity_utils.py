import sys, pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))

import unittest, math
from recommendation_engine.similarity import cosine, pearson, jaccard, euclidean_similarity, overlap_coefficient
from recommendation_engine.utils import clamp, mean, stddev, normalize_scores, top_k, decay, tokenize, weighted_average
class TestSimilarity(unittest.TestCase):
    def test_cosine_identical(self): self.assertAlmostEqual(cosine({"a":1,"b":2},{"a":1,"b":2}),1.0)
    def test_cosine_disjoint(self): self.assertEqual(cosine({"a":1},{"b":1}),0.0)
    def test_pearson_positive(self): self.assertGreater(pearson({"a":1,"b":2,"c":3},{"a":2,"b":4,"c":6}),0.99)
    def test_pearson_negative(self): self.assertLess(pearson({"a":1,"b":2,"c":3},{"a":3,"b":2,"c":1}),-0.99)
    def test_pearson_too_few(self): self.assertEqual(pearson({"a":1},{"a":1}),0.0)
    def test_jaccard(self): self.assertAlmostEqual(jaccard([1,2],[2,3]),1/3)
    def test_euclidean(self): self.assertAlmostEqual(euclidean_similarity({"a":1},{"a":1}),1.0)
    def test_overlap(self): self.assertAlmostEqual(overlap_coefficient([1,2],[2,3,4]),0.5)
class TestUtils(unittest.TestCase):
    def test_clamp(self): self.assertEqual(clamp(9,0,5),5)
    def test_mean_empty(self): self.assertEqual(mean([]),0.0)
    def test_stddev(self): self.assertAlmostEqual(stddev([2,2,2]),0.0)
    def test_normalize(self):
        n=normalize_scores({"a":0,"b":10}); self.assertEqual(n,{"a":0.0,"b":1.0})
    def test_normalize_constant(self): self.assertEqual(normalize_scores({"a":3}),{"a":1.0})
    def test_top_k_order(self): self.assertEqual(top_k({"a":1,"b":3,"c":2},2),[("b",3),("c",2)])
    def test_decay_half_life(self): self.assertAlmostEqual(decay(30,30),0.5)
    def test_tokenize(self): self.assertEqual(tokenize("Hello, World! 42"),["hello","world","42"])
    def test_weighted_average(self): self.assertAlmostEqual(weighted_average([(10,1),(0,3)]),2.5)
if __name__=="__main__": unittest.main()
