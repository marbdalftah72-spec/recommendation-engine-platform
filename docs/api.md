# API-like interface

`RecommendationAPI` mirrors a REST surface without a web framework, so
any HTTP layer can wrap it directly. Every method returns plain
dictionaries ready for JSON serialization.

| Method | Purpose |
| --- | --- |
| `health()` | status plus catalog statistics |
| `create_user(...)` / `create_item(...)` | add catalog entities |
| `get_user(id)` / `get_item(id)` | fetch one entity |
| `list_users()` / `list_items(category=None)` | list entities |
| `add_rating(user, item, value)` | record or replace a rating |
| `add_event(user, item, kind)` | record view/click/like/save/complete/skip |
| `recommend(user, k, strategy, category, diversify)` | ranked recommendations with reasons |
| `similar_items(item, k, method)` | content or collaborative neighbors |
| `predict_rating(user, item)` | collaborative rating prediction |
| `explain(user, item)` | explanation with component scores |
| `onboarding(k)` | diverse popular items for new users |
| `trending(k)` / `top_rated(k, category)` | popularity surfaces |
| `evaluate(k, strategy)` | offline holdout metrics |
| `catalog_report()` / `user_report(id)` / `recommendation_report(id)` | reports |
| `markdown_report()` | Markdown catalog report |
| `save(path)` / `RecommendationAPI.load(path)` | JSON persistence |
| `configure(**kwargs)` | update engine weights and limits |

Errors: `ValidationError` for bad input, `NotFoundError` for unknown
ids, `DuplicateError` for repeated ids, `ConfigurationError` for bad
weights, `PersistenceError` for file failures.
