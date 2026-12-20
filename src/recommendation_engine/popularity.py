"""Popularity, Bayesian average and trending scores."""
from __future__ import annotations
import time
from collections import Counter
from .utils import decay, top_k, normalize_scores

class PopularityEngine:
    def __init__(self,store,prior_count=10.0,prior_mean=3.5,half_life_days=30.0):
        self.store=store; self.prior_count=prior_count; self.prior_mean=prior_mean; self.half_life=half_life_days
    def bayesian_average(self,item_id):
        ratings=self.store.ratings_for_item(item_id)
        total=sum(r.value for r in ratings)+self.prior_count*self.prior_mean
        return total/(len(ratings)+self.prior_count)
    def rating_count(self,item_id): return len(self.store.ratings_for_item(item_id))
    def event_weight(self,item_id,now=None):
        now=now if now is not None else time.time(); total=0.0
        kind_weight={"view":0.2,"click":0.5,"like":1.0,"save":1.2,"complete":1.5,"skip":-0.5}
        for e in self.store.events:
            if e.item_id!=item_id: continue
            age_days=max(0.0,(now-(e.timestamp or now))/86400.0)
            total+=kind_weight.get(e.kind,0.5)*e.weight*decay(age_days,self.half_life)
        return total
    def score_all(self,candidates=None,now=None):
        cand=list(candidates) if candidates is not None else list(self.store.items)
        raw={}
        for i in cand:
            quality=(self.bayesian_average(i)-1.0)/4.0
            volume=min(1.0,self.rating_count(i)/50.0)
            trend=min(1.0,max(0.0,self.event_weight(i,now))/20.0)
            raw[i]=0.6*quality+0.25*volume+0.15*trend
        return raw
    def top(self,k=10,category=None,now=None):
        cand=[i.item_id for i in self.store.items.values() if category is None or i.category==category.lower()]
        return top_k(self.score_all(cand,now),k)
    def trending(self,k=10,now=None):
        raw={i:max(0.0,self.event_weight(i,now)) for i in self.store.items}
        return top_k(raw,k)
