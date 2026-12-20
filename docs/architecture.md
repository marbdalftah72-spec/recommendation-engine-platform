# Architecture

The platform is layered so each subsystem can be tested and replaced
independently:

1. **Domain layer** — `models.py`, `validation.py`, `config.py`,
   `errors.py`. Immutable dataclasses validate themselves on creation.
2. **Data layer** — `store.py`. `DataStore` owns users, items, ratings
   and events, enforces referential integrity, and persists to JSON.
3. **Signal layer** — `collaborative.py`, `content_based.py`,
   `popularity.py`, `cold_start.py`. Each engine scores candidate items
   for a user in a comparable range.
4. **Fusion layer** — `hybrid.py` (weighted blending after min-max
   normalization, reciprocal rank fusion) and `diversity.py`
   (MMR re-ranking, category caps).
5. **Orchestration** — `pipeline.py` selects a strategy, adjusts weights
   for cold users, filters seen items and categories, re-ranks for
   diversity, and attaches explanations (`explain.py`).
6. **Interfaces** — `api.py` (`RecommendationAPI`, mirroring a REST
   surface) and `cli.py` (argparse subcommands).
7. **Quality layer** — `evaluation.py` (offline metrics, holdout) and
   `reporting.py` (dict / JSON / Markdown reports).

Data flow for a recommendation request:

```
user_id -> candidates (unseen, optional category)
        -> component scores (collaborative, content, popularity)
        -> normalization + weighted blend (cold users re-weighted)
        -> MMR diversity re-rank + category cap
        -> ranked Recommendation objects with reasons and components
```
