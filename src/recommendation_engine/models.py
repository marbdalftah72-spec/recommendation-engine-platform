"""Core domain models."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any
from .validation import validate_id, validate_text, validate_rating, validate_tags, validate_timestamp

@dataclass(frozen=True)
class User:
    user_id: str
    display_name: str = ""
    preferred_categories: tuple[str,...] = ()
    preferred_tags: tuple[str,...] = ()
    def __post_init__(self):
        object.__setattr__(self,"user_id",validate_id(self.user_id,"user_id"))
        object.__setattr__(self,"display_name",validate_text(self.display_name or self.user_id,"display_name",200))
        object.__setattr__(self,"preferred_categories",validate_tags(self.preferred_categories,"preferred_categories"))
        object.__setattr__(self,"preferred_tags",validate_tags(self.preferred_tags,"preferred_tags"))
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(d["user_id"],d.get("display_name",""),tuple(d.get("preferred_categories",())),tuple(d.get("preferred_tags",())))

@dataclass(frozen=True)
class Item:
    item_id: str
    title: str
    category: str = "general"
    tags: tuple[str,...] = ()
    description: str = ""
    year: int | None = None
    quality: float = 0.0
    def __post_init__(self):
        object.__setattr__(self,"item_id",validate_id(self.item_id,"item_id"))
        object.__setattr__(self,"title",validate_text(self.title,"title",300))
        object.__setattr__(self,"category",validate_text(self.category,"category",100).lower())
        object.__setattr__(self,"tags",validate_tags(self.tags))
        object.__setattr__(self,"description",validate_text(self.description,"description",2000,True))
        if self.year is not None and not (0 < int(self.year) < 10000): raise ValueError("year out of range")
        if not (0.0 <= float(self.quality) <= 5.0): raise ValueError("quality must be 0..5")
    def tokens(self):
        from .utils import tokenize
        return list(self.tags)+[self.category]+tokenize(self.title)+tokenize(self.description)
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(d["item_id"],d["title"],d.get("category","general"),tuple(d.get("tags",())),d.get("description",""),d.get("year"),d.get("quality",0.0))

@dataclass(frozen=True)
class Rating:
    user_id: str
    item_id: str
    value: float
    timestamp: float | None = None
    def __post_init__(self):
        object.__setattr__(self,"user_id",validate_id(self.user_id,"user_id"))
        object.__setattr__(self,"item_id",validate_id(self.item_id,"item_id"))
        object.__setattr__(self,"value",validate_rating(self.value))
        object.__setattr__(self,"timestamp",validate_timestamp(self.timestamp))
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(d["user_id"],d["item_id"],d["value"],d.get("timestamp"))

@dataclass(frozen=True)
class Event:
    user_id: str
    item_id: str
    kind: str = "view"
    weight: float = 1.0
    timestamp: float | None = None
    def __post_init__(self):
        object.__setattr__(self,"user_id",validate_id(self.user_id,"user_id"))
        object.__setattr__(self,"item_id",validate_id(self.item_id,"item_id"))
        k=validate_text(self.kind,"kind",50).lower()
        if k not in {"view","click","like","save","complete","skip"}: raise ValueError(f"unknown event kind {k}")
        object.__setattr__(self,"kind",k)
        if float(self.weight)<0: raise ValueError("weight must not be negative")
        object.__setattr__(self,"timestamp",validate_timestamp(self.timestamp))
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(d["user_id"],d["item_id"],d.get("kind","view"),d.get("weight",1.0),d.get("timestamp"))

@dataclass
class Recommendation:
    item_id: str
    score: float
    rank: int = 0
    title: str = ""
    category: str = ""
    reasons: list[str] = field(default_factory=list)
    components: dict[str,float] = field(default_factory=dict)
    def to_dict(self): return asdict(self)

@dataclass
class Explanation:
    item_id: str
    summary: str
    reasons: list[str] = field(default_factory=list)
    components: dict[str,float] = field(default_factory=dict)
    def to_dict(self): return asdict(self)
