# Recommendation Engine Platform

A runnable, standard-library-only Python platform for building
recommendation systems: hybrid collaborative filtering, content-based
filtering, popularity and trending signals, cold-start handling,
diversity-aware re-ranking, human-readable explanations, offline
evaluation, reporting, and JSON persistence — exposed through both a
command line interface and an API-like facade that mirrors a REST surface.

## Highlights

- **Six strategies**: `hybrid`, `collaborative`, `content`, `popularity`,
  `cold_start`, and reciprocal-rank `fusion`.
- **User-based CF** (Pearson neighbors, mean-centered prediction) and
  **item-based CF** (adjusted cosine).
- **Content engine** with TF-IDF item profiles and signed user profiles
  (liked items attract, disliked items repel).
- **Popularity engine**: Bayesian average, rating volume, and
  time-decayed trending from interaction events.
- **Cold start** for new users (preference + popularity + exploration)
  and onboarding item selection.
- **Diversity**: maximal marginal relevance re-ranking plus per-category caps.
- **Explanations** for every recommendation, naming the strongest signal.
- **Evaluation**: precision@k, recall@k, hit rate, MRR, MAP, NDCG@k,
  catalog coverage, intra-list diversity, RMSE and MAE, with a
  deterministic holdout splitter.
- **Reporting**: catalog / user / recommendation / evaluation reports as
  dictionaries, JSON, or Markdown.
- **Persistence**: full catalog save/load as JSON.
- **Validation**: identifiers, ratings, tags, weights, config.

## Quick start

No installation or third-party packages are required (Python 3.10+).

```bash
cd project15-recommendation-engine-platform
PYTHONPATH=src python3 -m recommendation_engine.cli demo
PYTHONPATH=src python3 -m recommendation_engine.cli recommend --user user-01 --k 5
PYTHONPATH=src python3 -m recommendation_engine.cli similar --item film-01
PYTHONPATH=src python3 -m recommendation_engine.cli evaluate --k 5
PYTHONPATH=src python3 -m recommendation_engine.cli report --format markdown
```

## Python API

```python
from recommendation_engine import RecommendationAPI, build_demo_store

api = RecommendationAPI(build_demo_store())
print(api.health())
for rec in api.recommend("user-01", k=5)["recommendations"]:
    print(rec["rank"], rec["title"], rec["score"], rec["reasons"][:1])

# Build your own catalog
api = RecommendationAPI()
api.create_user("u1", "User One", preferred_tags=["sci-fi"])
api.create_item("i1", "Space Film", "film", tags=["sci-fi"])
api.create_item("i2", "Garden Notes", "book", tags=["nature"])
api.add_rating("u1", "i1", 5)
print(api.recommend("u1", k=1))
print(api.evaluate(k=5))
api.save("catalog.json")
```

## Architecture

```
src/recommendation_engine/
  models.py          User / Item / Rating / Event / Recommendation
  validation.py      shared input validation
  config.py          EngineConfig (weights, limits, priors)
  store.py           in-memory DataStore + JSON persistence
  similarity.py      cosine, Pearson, Jaccard, adjusted cosine, ...
  collaborative.py   user-based CF, item-based CF, blended engine
  content_based.py   TF-IDF profiles and content scoring
  popularity.py      Bayesian average, volume, trending decay
  hybrid.py          weighted blending, reciprocal rank fusion
  cold_start.py      new-user / new-item strategies, onboarding
  diversity.py       MMR re-ranking, category caps
  evaluation.py      ranking metrics, holdout, coverage, diversity
  explain.py         human-readable explanations
  pipeline.py        strategy orchestration -> ranked recommendations
  reporting.py       dict / JSON / Markdown reports
  api.py             API-like facade (RecommendationAPI)
  cli.py             argparse command line interface
  demo_data.py       deterministic demo catalog
  utils.py, errors.py
```

See `docs/` for architecture, algorithms, the API surface, CLI usage,
and evaluation methodology. `examples/quickstart.py` is a runnable tour.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Design notes

- Scores from each subsystem are min-max normalized before weighted
  blending, so no single signal dominates by scale alone.
- Cold users automatically shift weight away from collaborative
  filtering toward content and popularity signals.
- Seen items (rated, completed, saved, liked) are excluded by default.
- Every recommendation carries component scores and reasons, making the
  system inspectable end to end.

## License

MIT — see `LICENSE`.


---

## 🖼️ Project Snapshot

![Recommendation Engine Platform cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Recommendation%20Engine&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Recommendation Engine Platform repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=recommendation-engine-platform&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [💼 LinkedIn](https://www.linkedin.com/in/ammar-abdelfttah-4279b0325/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
