"""Hybrid blending: weighted scores and reciprocal rank fusion."""
from __future__ import annotations
from .utils import normalize_scores, top_k

def weighted_blend(component_scores, weights):
    """component_scores: {name:{item:score}}; weights: {name:float}."""
    items=set()
    for scores in component_scores.values(): items.update(scores)
    normalized={name:normalize_scores(scores) for name,scores in component_scores.items()}
    total_weight=sum(weights.get(name,0.0) for name in component_scores) or 1.0
    blended={}; components={}
    for item in items:
        comp={name:normalized[name].get(item,0.0) for name in component_scores}
        components[item]=comp
        blended[item]=sum(comp[name]*weights.get(name,0.0) for name in comp)/total_weight
    return blended, components

def reciprocal_rank_fusion(rankings, k=60):
    """rankings: list of ordered item-id lists."""
    scores={}
    for ranking in rankings:
        for rank,item in enumerate(ranking,start=1):
            scores[item]=scores.get(item,0.0)+1.0/(k+rank)
    return scores

def rank_items(scores, limit=None):
    ranked=top_k(scores, limit if limit is not None else len(scores))
    return ranked
