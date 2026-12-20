"""Content-based filtering with TF-IDF style item profiles."""
from __future__ import annotations
import math
from collections import Counter, defaultdict
from .similarity import cosine
from .utils import top_k

class ContentBasedEngine:
    def __init__(self,store):
        self.store=store; self._idf=None; self._profiles={}
    def _build(self):
        docs={i:item.tokens() for i,item in self.store.items.items()}
        df=Counter()
        for tokens in docs.values(): df.update(set(tokens))
        n=max(1,len(docs))
        self._idf={t:math.log((n+1)/(c+1))+1.0 for t,c in df.items()}
        self._profiles={}
        for item_id,tokens in docs.items():
            counts=Counter(tokens); total=max(1,len(tokens))
            self._profiles[item_id]={t:(c/total)*self._idf.get(t,1.0) for t,c in counts.items()}
    def item_profile(self,item_id):
        if self._idf is None: self._build()
        return dict(self._profiles.get(item_id,{}))
    def user_profile(self,user_id):
        if self._idf is None: self._build()
        profile=defaultdict(float); user=self.store.get_user(user_id)
        for rating in self.store.ratings_for_user(user_id):
            weight=(rating.value-3.0)  # liked items pull, disliked push away
            for token,val in self._profiles.get(rating.item_id,{}).items():
                profile[token]+=weight*val
        for tag in user.preferred_tags: profile[tag]+=0.8
        for cat in user.preferred_categories: profile[cat]+=0.6
        return {t:v for t,v in profile.items() if v>0}
    def score_item(self,user_id,item_id):
        return max(0.0,cosine(self.user_profile(user_id),self.item_profile(item_id)))
    def score_all(self,user_id,candidates=None):
        seen=self.store.seen_items(user_id)
        cand=list(candidates) if candidates is not None else [i for i in self.store.items if i not in seen]
        profile=self.user_profile(user_id)
        if not profile: return {i:0.0 for i in cand}
        return {i:max(0.0,cosine(profile,self.item_profile(i))) for i in cand}
    def similar_items(self,item_id,k=10):
        base=self.item_profile(item_id)
        sims={i:cosine(base,self.item_profile(i)) for i in self.store.items if i!=item_id}
        return [(i,s) for i,s in top_k({i:s for i,s in sims.items() if s>0},k)]
    def top_profile_terms(self,user_id,k=10):
        return top_k(self.user_profile(user_id),k)
