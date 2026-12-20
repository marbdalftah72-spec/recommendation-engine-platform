"""Cold-start strategies for new users and new items."""
from __future__ import annotations
from .popularity import PopularityEngine
from .diversity import apply_category_cap
from .utils import top_k

class ColdStartEngine:
    def __init__(self,store,config=None):
        self.store=store; self.config=config
        self.popularity=PopularityEngine(store)
    def is_cold_user(self,user_id,threshold=3):
        return len(self.store.ratings_for_user(user_id))<threshold
    def is_cold_item(self,item_id,threshold=3):
        return len(self.store.ratings_for_item(item_id))<threshold
    def score_all(self,user_id,candidates=None):
        user=self.store.get_user(user_id)
        cand=list(candidates) if candidates is not None else list(self.store.items)
        pop=self.popularity.score_all(cand); scores={}
        for item_id in cand:
            item=self.store.items[item_id]; score=pop.get(item_id,0.0)
            if item.category in user.preferred_categories: score+=0.25
            overlap=len(set(item.tags)&set(user.preferred_tags))
            score+=0.1*min(3,overlap)
            if self.is_cold_item(item_id): score+=0.03  # exploration bonus
            scores[item_id]=score
        return scores
    def recommend_ids(self,user_id,k=10):
        seen=self.store.seen_items(user_id)
        cand=[i for i in self.store.items if i not in seen]
        ordered=[i for i,_ in top_k(self.score_all(user_id,cand),len(cand))]
        cap=self.config.max_per_category if self.config else 4
        return apply_category_cap(self.store,ordered,k,cap)
    def onboarding_items(self,k=10):
        """Diverse popular items to ask a new user about."""
        ordered=[i for i,_ in self.popularity.top(k=len(self.store.items))]
        return apply_category_cap(self.store,ordered,k,2)
