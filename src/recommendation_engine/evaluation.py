"""Offline evaluation metrics and holdout splitting."""
from __future__ import annotations
import math, random
from collections import defaultdict
from .diversity import item_similarity

def precision_at_k(recommended,relevant,k):
    if k<=0: return 0.0
    return len(set(recommended[:k])&set(relevant))/k
def recall_at_k(recommended,relevant,k):
    if not relevant: return 0.0
    return len(set(recommended[:k])&set(relevant))/len(set(relevant))
def hit_rate(recommended,relevant,k):
    return 1.0 if set(recommended[:k])&set(relevant) else 0.0
def reciprocal_rank(recommended,relevant):
    rel=set(relevant)
    for rank,item in enumerate(recommended,start=1):
        if item in rel: return 1.0/rank
    return 0.0
def average_precision(recommended,relevant):
    rel=set(relevant)
    if not rel: return 0.0
    hits=0; total=0.0
    for rank,item in enumerate(recommended,start=1):
        if item in rel: hits+=1; total+=hits/rank
    return total/len(rel)
def ndcg_at_k(recommended,relevant,k,gains=None):
    rel=set(relevant); dcg=0.0
    for rank,item in enumerate(recommended[:k],start=1):
        gain=(gains or {}).get(item,1.0 if item in rel else 0.0)
        dcg+=gain/math.log2(rank+1)
    ideal=sorted(((gains or {}).get(i,1.0) for i in rel),reverse=True)[:k]
    idcg=sum(g/math.log2(r+1) for r,g in enumerate(ideal,start=1))
    return dcg/idcg if idcg else 0.0
def coverage(all_recommended,catalog_size):
    flat=set()
    for recs in all_recommended: flat.update(recs)
    return len(flat)/catalog_size if catalog_size else 0.0
def intra_list_diversity(store,item_ids):
    if len(item_ids)<2: return 0.0
    sims=[item_similarity(store,a,b) for i,a in enumerate(item_ids) for b in item_ids[i+1:]]
    return 1.0-(sum(sims)/len(sims) if sims else 0.0)
def rmse(pairs):
    return math.sqrt(sum((p-a)**2 for p,a in pairs)/len(pairs)) if pairs else 0.0
def mae(pairs):
    return sum(abs(p-a) for p,a in pairs)/len(pairs) if pairs else 0.0

def holdout_split(store,fraction=0.2,seed=42,min_ratings=5):
    """Return {user_id: held_out_item_ids} for users with enough ratings."""
    rng=random.Random(seed); held={}
    for user_id in store.users:
        ratings=store.ratings_for_user(user_id)
        if len(ratings)<min_ratings: continue
        liked=[r.item_id for r in ratings if r.value>=4.0]
        if not liked: continue
        rng.shuffle(liked)
        count=max(1,int(round(len(liked)*fraction)))
        held[user_id]=liked[:count]
    return held

def evaluate_rankings(rankings,relevant_map,k=10):
    users=[u for u in relevant_map if relevant_map[u]]
    if not users: return {"users":0}
    def avg(fn): return sum(fn(u) for u in users)/len(users)
    return {
        "users":len(users),"k":k,
        "precision_at_k":avg(lambda u:precision_at_k(rankings.get(u,[]),relevant_map[u],k)),
        "recall_at_k":avg(lambda u:recall_at_k(rankings.get(u,[]),relevant_map[u],k)),
        "hit_rate":avg(lambda u:hit_rate(rankings.get(u,[]),relevant_map[u],k)),
        "mrr":avg(lambda u:reciprocal_rank(rankings.get(u,[]),relevant_map[u])),
        "map":avg(lambda u:average_precision(rankings.get(u,[]),relevant_map[u])),
        "ndcg_at_k":avg(lambda u:ndcg_at_k(rankings.get(u,[]),relevant_map[u],k)),
    }
