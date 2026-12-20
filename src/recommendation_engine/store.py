"""In-memory store with JSON persistence."""
from __future__ import annotations
import json, pathlib
from collections import defaultdict
from .models import User, Item, Rating, Event
from .errors import DuplicateError, NotFoundError, PersistenceError

class DataStore:
    def __init__(self):
        self.users: dict[str,User]={}; self.items: dict[str,Item]={}
        self.ratings: list[Rating]=[]; self.events: list[Event]=[]
        self._rating_index: dict[tuple[str,str],Rating]={}
    # users / items
    def add_user(self,user:User,replace=False):
        if user.user_id in self.users and not replace: raise DuplicateError(f"user {user.user_id} exists")
        self.users[user.user_id]=user; return user
    def add_item(self,item:Item,replace=False):
        if item.item_id in self.items and not replace: raise DuplicateError(f"item {item.item_id} exists")
        self.items[item.item_id]=item; return item
    def get_user(self,user_id):
        try: return self.users[user_id]
        except KeyError: raise NotFoundError(f"user {user_id} not found")
    def get_item(self,item_id):
        try: return self.items[item_id]
        except KeyError: raise NotFoundError(f"item {item_id} not found")
    def remove_user(self,user_id):
        self.get_user(user_id); del self.users[user_id]
        self.ratings=[r for r in self.ratings if r.user_id!=user_id]
        self.events=[e for e in self.events if e.user_id!=user_id]; self._rebuild_index()
    def remove_item(self,item_id):
        self.get_item(item_id); del self.items[item_id]
        self.ratings=[r for r in self.ratings if r.item_id!=item_id]
        self.events=[e for e in self.events if e.item_id!=item_id]; self._rebuild_index()
    def _rebuild_index(self): self._rating_index={(r.user_id,r.item_id):r for r in self.ratings}
    # ratings / events
    def add_rating(self,rating:Rating,replace=True):
        self.get_user(rating.user_id); self.get_item(rating.item_id)
        key=(rating.user_id,rating.item_id)
        if key in self._rating_index:
            if not replace: raise DuplicateError("rating exists")
            self.ratings=[r for r in self.ratings if (r.user_id,r.item_id)!=key]
        self.ratings.append(rating); self._rating_index[key]=rating; return rating
    def add_event(self,event:Event):
        self.get_user(event.user_id); self.get_item(event.item_id); self.events.append(event); return event
    def ratings_for_user(self,user_id): return [r for r in self.ratings if r.user_id==user_id]
    def ratings_for_item(self,item_id): return [r for r in self.ratings if r.item_id==item_id]
    def user_rating_map(self,user_id): return {r.item_id:r.value for r in self.ratings_for_user(user_id)}
    def item_rating_map(self,item_id): return {r.user_id:r.value for r in self.ratings_for_item(item_id)}
    def seen_items(self,user_id):
        seen={r.item_id for r in self.ratings if r.user_id==user_id}
        seen.update(e.item_id for e in self.events if e.user_id==user_id and e.kind in {"complete","save","like"})
        return seen
    def categories(self): return sorted({i.category for i in self.items.values()})
    def items_in_category(self,category): return [i for i in self.items.values() if i.category==category.lower()]
    def stats(self):
        return {"users":len(self.users),"items":len(self.items),"ratings":len(self.ratings),
                "events":len(self.events),"categories":len(self.categories()),
                "density":(len(self.ratings)/(len(self.users)*len(self.items)) if self.users and self.items else 0.0),
                "mean_rating":(sum(r.value for r in self.ratings)/len(self.ratings) if self.ratings else 0.0)}
    def to_dict(self):
        return {"users":[u.to_dict() for u in self.users.values()],
                "items":[i.to_dict() for i in self.items.values()],
                "ratings":[r.to_dict() for r in self.ratings],
                "events":[e.to_dict() for e in self.events]}
    @classmethod
    def from_dict(cls,data):
        s=cls()
        for u in data.get("users",[]): s.add_user(User.from_dict(u))
        for i in data.get("items",[]): s.add_item(Item.from_dict(i))
        for r in data.get("ratings",[]): s.add_rating(Rating.from_dict(r))
        for e in data.get("events",[]): s.add_event(Event.from_dict(e))
        return s
    def save(self,path):
        p=pathlib.Path(path)
        try:
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(json.dumps(self.to_dict(),indent=2,sort_keys=True),encoding="utf-8")
        except OSError as exc: raise PersistenceError(str(exc)) from exc
        return str(p)
    @classmethod
    def load(cls,path):
        p=pathlib.Path(path)
        try: data=json.loads(p.read_text(encoding="utf-8"))
        except (OSError,json.JSONDecodeError) as exc: raise PersistenceError(str(exc)) from exc
        return cls.from_dict(data)
