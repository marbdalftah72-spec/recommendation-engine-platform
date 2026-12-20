"""API-like facade: one object exposing every platform operation.

This mirrors a REST surface (create / read / recommend / evaluate / report)
without requiring a web framework, so it can be wrapped by any HTTP layer.
"""
from __future__ import annotations
from .config import EngineConfig
from .models import User, Item, Rating, Event
from .pipeline import RecommendationPipeline
from .store import DataStore
from .evaluation import holdout_split, evaluate_rankings
from .reporting import catalog_report, user_report, recommendation_report, evaluation_report, to_markdown
from .explain import explain_recommendation
from .validation import validate_k

class RecommendationAPI:
    def __init__(self,store=None,config=None):
        self.store=store or DataStore()
        self.config=(config or EngineConfig()).validate()
        self.pipeline=RecommendationPipeline(self.store,self.config)
    def _refresh(self): self.pipeline=RecommendationPipeline(self.store,self.config)
    def health(self): return {"status":"ok","version":"1.0.0",**self.store.stats()}
    # --- catalog -----------------------------------------------------
    def create_user(self,user_id,display_name="",preferred_categories=(),preferred_tags=()):
        user=self.store.add_user(User(user_id,display_name,tuple(preferred_categories),tuple(preferred_tags)))
        return user.to_dict()
    def create_item(self,item_id,title,category="general",tags=(),description="",year=None,quality=0.0):
        item=self.store.add_item(Item(item_id,title,category,tuple(tags),description,year,quality))
        self._refresh(); return item.to_dict()
    def get_user(self,user_id): return self.store.get_user(user_id).to_dict()
    def get_item(self,item_id): return self.store.get_item(item_id).to_dict()
    def list_users(self): return [u.to_dict() for u in self.store.users.values()]
    def list_items(self,category=None):
        return [i.to_dict() for i in self.store.items.values() if category is None or i.category==category.lower()]
    def add_rating(self,user_id,item_id,value,timestamp=None):
        rating=self.store.add_rating(Rating(user_id,item_id,value,timestamp)); self._refresh()
        return rating.to_dict()
    def add_event(self,user_id,item_id,kind="view",weight=1.0,timestamp=None):
        return self.store.add_event(Event(user_id,item_id,kind,weight,timestamp)).to_dict()
    # --- recommendation ---------------------------------------------
    def recommend(self,user_id,k=10,strategy="hybrid",category=None,diversify=True):
        recs=self.pipeline.recommend(user_id,k,strategy,category,diversify)
        return {"user_id":user_id,"strategy":strategy,"recommendations":[r.to_dict() for r in recs]}
    def similar_items(self,item_id,k=10,method="content"):
        return {"item_id":item_id,"similar":self.pipeline.similar_items(item_id,k,method)}
    def predict_rating(self,user_id,item_id):
        return {"user_id":user_id,"item_id":item_id,"predicted":self.pipeline.predict_rating(user_id,item_id)}
    def explain(self,user_id,item_id):
        scores,components=self.pipeline.score(user_id)
        return explain_recommendation(self.store,user_id,item_id,components.get(item_id,{})).to_dict()
    def onboarding(self,k=10):
        validate_k(k)
        return {"items":[self.store.items[i].to_dict() for i in self.pipeline.cold_start.onboarding_items(k)]}
    def trending(self,k=10):
        validate_k(k)
        return {"trending":[{"item_id":i,"title":self.store.items[i].title,"score":round(s,4)}
                             for i,s in self.pipeline.popularity.trending(k)]}
    def top_rated(self,k=10,category=None):
        validate_k(k)
        return {"top":[{"item_id":i,"title":self.store.items[i].title,"score":round(s,4)}
                        for i,s in self.pipeline.popularity.top(k,category)]}
    # --- evaluation / reporting / persistence ------------------------
    def evaluate(self,k=10,strategy="hybrid",seed=42):
        validate_k(k)
        held=holdout_split(self.store,seed=seed)
        # Proper holdout: train on a copy with held-out ratings removed,
        # so held items are unseen candidates during evaluation.
        held_pairs={(u,i) for u,items in held.items() for i in items}
        data=self.store.to_dict()
        data["ratings"]=[r for r in data["ratings"] if (r["user_id"],r["item_id"]) not in held_pairs]
        data["events"]=[e for e in data["events"] if (e["user_id"],e["item_id"]) not in held_pairs]
        train_pipeline=RecommendationPipeline(DataStore.from_dict(data),self.config)
        rankings={}
        for user_id,held_items in held.items():
            recs=train_pipeline.recommend(user_id,k,strategy,diversify=False,explain=False)
            rankings[user_id]=[r.item_id for r in recs]
        metrics=evaluate_rankings(rankings,held,k)
        return evaluation_report(metrics,list(rankings.values()),len(self.store.items))
    def catalog_report(self): return catalog_report(self.store)
    def user_report(self,user_id): return user_report(self.store,user_id)
    def recommendation_report(self,user_id,k=10,strategy="hybrid"):
        recs=self.pipeline.recommend(user_id,k,strategy)
        return recommendation_report(self.store,user_id,recs)
    def markdown_report(self,title="Catalog Report"):
        return to_markdown(title,self.catalog_report())
    def save(self,path): return {"saved":self.store.save(path)}
    @classmethod
    def load(cls,path,config=None): return cls(DataStore.load(path),config)
    def configure(self,**kwargs):
        data=self.config.to_dict(); data.update(kwargs)
        self.config=EngineConfig.from_dict(data); self._refresh()
        return self.config.to_dict()
