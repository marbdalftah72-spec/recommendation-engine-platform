# Evaluation

Offline evaluation uses a deterministic holdout: for each user with at
least five ratings, a seeded shuffle of their liked items (rating >= 4)
holds out a fraction as ground truth. The pipeline then recommends
without diversity re-ranking and metrics are averaged over users.

Metrics provided in `evaluation.py`:

- `precision_at_k`, `recall_at_k`, `hit_rate` — set overlap at rank k.
- `reciprocal_rank` / MRR — position of the first relevant item.
- `average_precision` / MAP — precision at each relevant rank.
- `ndcg_at_k` — graded relevance with logarithmic position discount.
- `coverage` — share of the catalog ever recommended.
- `intra_list_diversity` — one minus mean pairwise item similarity.
- `rmse`, `mae` — rating prediction error.

Held-out ratings (and matching events) are removed from a training copy
of the catalog before recommending, so held items are genuinely unseen
candidates. Use the metrics to compare strategies and configurations
relative to each other, which is how the test suite and CLI use them.
