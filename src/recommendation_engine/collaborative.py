"""User-based and item-based collaborative filtering."""
from __future__ import annotations
from collections import defaultdict
from .similarity import pearson, cosine, adjusted_cosine
from .utils import mean, clamp, top_k

class UserBasedCF:
    def __init__(self, store, neighbors=20, min_overlap=2):
        self.store=store; self.neighbors=neighbors; self.min_overlap=min_overlap
    def similarity(self,user_a,user_b):
        a=self.store.user_rating_map(user_a); b=self.store.user_rating_map(user_b)
        if len(set(a)&set(b))<self.min_overlap: return 0.0
        return pearson(a,b)
    def nearest_neighbors(self,user_id):
        sims={}
        for other in self.store.users:
            if other==user_id: continue
            s=self.similarity(user_id,other)
            if s>0: sims[other]=s
        return top_k(sims,self.neighbors)
    def predict(self,user_id,item_id):
        target=self.store.user_rating_map(user_id)
        if item_id in target: return target[item_id]
        base=mean(target.values()) if target else 3.5
        num=den=0.0
        for other,sim in self.nearest_neighbors(user_id):
            ratings=self.store.user_rating_map(other)
            if item_id not in ratings: continue
            num+=sim*(ratings[item_id]-mean(ratings.values())); den+=abs(sim)
        return clamp(base+num/den,1.0,5.0) if den else base
    def score_all(self,user_id,candidates=None):
        seen=self.store.seen_items(user_id)
        cand=candidates if candidates is not None else [i for i in self.store.items if i not in seen]
        return {i:(self.predict(user_id,i)-1.0)/4.0 for i in cand}

class ItemBasedCF:
    def __init__(self, store, neighbors=20):
        self.store=store; self.neighbors=neighbors; self._sim_cache={}
    def _user_means(self):
        return {u:mean(self.store.user_rating_map(u).values()) for u in self.store.users if self.store.ratings_for_user(u)}
    def similarity(self,item_a,item_b):
        key=tuple(sorted((item_a,item_b)))
        if key not in self._sim_cache:
            self._sim_cache[key]=adjusted_cosine(self.store.item_rating_map(item_a),self.store.item_rating_map(item_b),self._user_means())
        return self._sim_cache[key]
    def similar_items(self,item_id,k=10):
        sims={i:self.similarity(item_id,i) for i in self.store.items if i!=item_id}
        return [(i,s) for i,s in top_k({i:s for i,s in sims.items() if s>0},k)]
    def predict(self,user_id,item_id):
        ratings=self.store.user_rating_map(user_id)
        if item_id in ratings: return ratings[item_id]
        num=den=0.0
        for other,value in ratings.items():
            sim=self.similarity(item_id,other)
            if sim>0: num+=sim*value; den+=sim
        if den: return clamp(num/den,1.0,5.0)
        return mean(ratings.values()) if ratings else 3.5
    def score_all(self,user_id,candidates=None):
        seen=self.store.seen_items(user_id)
        cand=candidates if candidates is not None else [i for i in self.store.items if i not in seen]
        return {i:(self.predict(user_id,i)-1.0)/4.0 for i in cand}

class CollaborativeEngine:
    """Blend of user-based and item-based predictions."""
    def __init__(self,store,neighbors=20,user_weight=0.5):
        self.user_cf=UserBasedCF(store,neighbors); self.item_cf=ItemBasedCF(store,neighbors)
        self.user_weight=user_weight; self.store=store
    def predict(self,user_id,item_id):
        return self.user_weight*self.user_cf.predict(user_id,item_id)+(1-self.user_weight)*self.item_cf.predict(user_id,item_id)
    def score_all(self,user_id,candidates=None):
        seen=self.store.seen_items(user_id)
        cand=list(candidates) if candidates is not None else [i for i in self.store.items if i not in seen]
        return {i:(self.predict(user_id,i)-1.0)/4.0 for i in cand}
