"""Engine configuration."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from .errors import ConfigurationError

@dataclass
class EngineConfig:
    collaborative_weight: float = 0.45
    content_weight: float = 0.35
    popularity_weight: float = 0.20
    min_ratings_for_cf: int = 3
    neighbors: int = 20
    diversity_lambda: float = 0.25
    max_per_category: int = 4
    popularity_prior_count: float = 10.0
    popularity_prior_mean: float = 3.5
    trending_half_life_days: float = 30.0
    exclude_seen: bool = True
    def validate(self):
        weights=[self.collaborative_weight,self.content_weight,self.popularity_weight]
        if any(w<0 for w in weights) or sum(weights)<=0:
            raise ConfigurationError("weights must be non-negative and not all zero")
        if not (0<=self.diversity_lambda<=1): raise ConfigurationError("diversity_lambda must be 0..1")
        if self.neighbors<1 or self.min_ratings_for_cf<0 or self.max_per_category<1:
            raise ConfigurationError("neighbor / rating / category limits are invalid")
        if self.popularity_prior_count<0 or not (1<=self.popularity_prior_mean<=5):
            raise ConfigurationError("popularity prior is invalid")
        if self.trending_half_life_days<=0: raise ConfigurationError("half life must be positive")
        return self
    def normalized_weights(self):
        self.validate(); total=self.collaborative_weight+self.content_weight+self.popularity_weight
        return {"collaborative":self.collaborative_weight/total,"content":self.content_weight/total,"popularity":self.popularity_weight/total}
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d):
        known={k:v for k,v in (d or {}).items() if k in cls.__dataclass_fields__}
        return cls(**known).validate()
