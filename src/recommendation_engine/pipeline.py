"""Recommendation pipeline orchestrating every subsystem."""
from __future__ import annotations
from .config import EngineConfig
from .collaborative import CollaborativeEngine
from .content_based import ContentBasedEngine
from .popularity import PopularityEngine
from .cold_start import ColdStartEngine
from .hybrid import weighted_blend, reciprocal_rank_fusion
from .diversity import mmr_rerank, apply_category_cap
from .explain import explain_recommendation
from .models import Recommendation
from .utils import top_k
from .validation import validate_k

STRATEGIES=("hybrid","collaborative","content","popularity","cold_start","fusion")

class RecommendationPipeline:
    def __init__(self,store,config=None):
        self.store=store; self.config=(config or EngineConfig()).validate()
        self.collaborative=CollaborativeEngine(store,neighbors=self.config.neighbors)
        self.content=ContentBasedEngine(store)
        self.popularity=PopularityEngine(store,self.config.popularity_prior_count,
            self.config.popularity_prior_mean,self.config.trending_half_life_days)
        self.cold_start=ColdStartEngine(store,self.config)
    def _candidates(self,user_id,category=None,exclude_seen=None):
        exclude=self.config.exclude_seen if exclude_seen is None else exclude_seen
        seen=self.store.seen_items(user_id) if exclude else set()
        return [i.item_id for i in self.store.items.values()
                if i.item_id not in seen and (category is None or i.category==category.lower())]
    def component_scores(self,user_id,candidates):
        return {
            "collaborative":self.collaborative.score_all(user_id,candidates),
            "content":self.content.score_all(user_id,candidates),
            "popularity":self.popularity.score_all(candidates),
        }
    def score(self,user_id,strategy="hybrid",category=None,exclude_seen=None):
        self.store.get_user(user_id)
        if strategy not in STRATEGIES: raise ValueError(f"strategy must be one of {STRATEGIES}")
        candidates=self._candidates(user_id,category,exclude_seen)
        if not candidates: return {}, {}
        cold=self.cold_start.is_cold_user(user_id,self.config.min_ratings_for_cf)
        if strategy=="cold_start" or (strategy=="hybrid" and cold and len(self.store.ratings_for_user(user_id))==0):
            scores=self.cold_start.score_all(user_id,candidates)
            return scores,{i:{"cold_start":scores[i]} for i in candidates}
        components=self.component_scores(user_id,candidates)
        if strategy in components:
            return components[strategy],{i:{strategy:components[strategy][i]} for i in candidates}
        if strategy=="fusion":
            rankings=[[i for i,_ in top_k(s,len(s))] for s in components.values()]
            scores=reciprocal_rank_fusion(rankings)
            return scores,{i:{n:components[n].get(i,0.0) for n in components} for i in candidates}
        weights=self.config.normalized_weights()
        if cold:  # trust collaborative less until enough history exists
            weights={"collaborative":weights["collaborative"]*0.4,
                     "content":weights["content"]+0.2,"popularity":weights["popularity"]+0.2}
        return weighted_blend(components,weights)
    def recommend(self,user_id,k=10,strategy="hybrid",category=None,diversify=True,explain=True,min_score=None):
        validate_k(k); self.store.get_user(user_id)
        scores,components=self.score(user_id,strategy,category)
        if min_score is not None: scores={i:s for i,s in scores.items() if s>=min_score}
        if not scores: return []
        if diversify and self.config.diversity_lambda>0:
            pool=dict(top_k(scores,min(len(scores),max(k*4,k))))
            ordered=mmr_rerank(self.store,pool,min(len(pool),k*2),self.config.diversity_lambda)
            ordered=apply_category_cap(self.store,ordered,k,self.config.max_per_category)
            if len(ordered)<k:
                ordered+= [i for i,_ in top_k(scores,len(scores)) if i not in ordered][:k-len(ordered)]
        else:
            ordered=[i for i,_ in top_k(scores,k)]
        results=[]
        for rank,item_id in enumerate(ordered[:k],start=1):
            item=self.store.items[item_id]
            comp={n:round(v,6) for n,v in components.get(item_id,{}).items()}
            reasons=explain_recommendation(self.store,user_id,item_id,comp).reasons if explain else []
            results.append(Recommendation(item_id=item_id,score=round(scores[item_id],6),rank=rank,
                title=item.title,category=item.category,reasons=reasons,components=comp))
        return results
    def similar_items(self,item_id,k=10,method="content"):
        validate_k(k); self.store.get_item(item_id)
        if method=="collaborative": pairs=self.collaborative.item_cf.similar_items(item_id,k)
        elif method=="content": pairs=self.content.similar_items(item_id,k)
        else: raise ValueError("method must be content or collaborative")
        return [{"item_id":i,"title":self.store.items[i].title,"similarity":round(s,6)} for i,s in pairs]
    def predict_rating(self,user_id,item_id):
        self.store.get_user(user_id); self.store.get_item(item_id)
        return round(self.collaborative.predict(user_id,item_id),4)
