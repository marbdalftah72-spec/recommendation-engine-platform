# Algorithms

## User-based collaborative filtering
Pearson correlation over co-rated items finds the nearest neighbors.
Prediction is mean-centered: the user's average rating plus the
similarity-weighted deviation of neighbors who rated the target item.

## Item-based collaborative filtering
Adjusted cosine similarity (ratings centered by each user's mean)
between items; prediction is the similarity-weighted average of the
user's own ratings of similar items. Similarities are cached.

## Content-based filtering
Items become TF-IDF vectors over tags, category, title and description
tokens. A user profile is the signed sum of item vectors weighted by
`rating - 3`, plus boosts for declared preferred tags and categories.
Scoring is cosine similarity, floored at zero.

## Popularity and trending
Bayesian average shrinks low-count items toward a prior mean. The final
popularity score mixes quality, rating volume, and event weight with
exponential time decay (configurable half life). Event kinds carry
different weights: complete > save > like > click > view > skip.

## Hybrid blending and fusion
Component scores are min-max normalized, then combined with configurable
weights. Reciprocal rank fusion is available when rank order matters
more than raw scores.

## Cold start
Users with no ratings get preference-aware popularity with an
exploration bonus for new items. Users with few ratings keep the hybrid
strategy but with collaborative weight reduced. Onboarding selects
popular items under a tight per-category cap so new users can express
broad tastes quickly.

## Diversity
Maximal marginal relevance trades relevance against redundancy
(tag Jaccard plus same-category penalty), followed by a hard
per-category cap with deferred backfill.
