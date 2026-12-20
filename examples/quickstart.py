"""Runnable tour of the platform. Run: PYTHONPATH=src python3 examples/quickstart.py"""
from recommendation_engine import RecommendationAPI, build_demo_store

def main():
    api = RecommendationAPI(build_demo_store())
    print("Health:", api.health())
    print("\nRecommendations for user-01 (hybrid):")
    for rec in api.recommend("user-01", k=5)["recommendations"]:
        print(f"  {rec['rank']}. {rec['title']} [{rec['category']}] score={rec['score']:.3f}")
        for reason in rec["reasons"][:2]:
            print(f"     - {reason}")
    print("\nCold-start user-new:")
    for rec in api.recommend("user-new", k=5)["recommendations"]:
        print(f"  {rec['rank']}. {rec['title']} [{rec['category']}]")
    print("\nSimilar to film-01:", [s["title"] for s in api.similar_items("film-01", 3)["similar"]])
    print("\nEvaluation:", api.evaluate(k=5))
    print("\nTrending:", [t["title"] for t in api.trending(3)["trending"]])

if __name__ == "__main__":
    main()
