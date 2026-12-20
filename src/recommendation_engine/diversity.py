"""Diversity-aware re-ranking (MMR and category caps)."""
from __future__ import annotations
from collections import Counter
from .similarity import jaccard

def item_similarity(store,a,b):
    ia,ib=store.items[a],store.items[b]
    tag_sim=jaccard(ia.tags,ib.tags)
    return 0.7*tag_sim+(0.3 if ia.category==ib.category else 0.0)

def mmr_rerank(store,scores,k,diversity_lambda=0.25):
    """Maximal marginal relevance; lambda=0 keeps pure score order."""
    remaining=dict(scores); selected=[]
    while remaining and len(selected)<k:
        best=None; best_value=None
        for item,score in remaining.items():
            redundancy=max((item_similarity(store,item,s) for s in selected),default=0.0)
            value=(1-diversity_lambda)*score-diversity_lambda*redundancy
            if best_value is None or value>best_value or (value==best_value and item<best):
                best,best_value=item,value
        selected.append(best); del remaining[best]
    return selected

def apply_category_cap(store,ordered_ids,k,max_per_category):
    counts=Counter(); out=[]; deferred=[]
    for item in ordered_ids:
        cat=store.items[item].category
        if counts[cat]<max_per_category: out.append(item); counts[cat]+=1
        else: deferred.append(item)
        if len(out)>=k: return out[:k]
    for item in deferred:
        if len(out)>=k: break
        out.append(item)
    return out[:k]

def category_distribution(store,item_ids):
    return dict(Counter(store.items[i].category for i in item_ids if i in store.items))
