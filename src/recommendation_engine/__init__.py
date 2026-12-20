"""Recommendation Engine Platform.

Hybrid collaborative + content + popularity recommendations with
cold-start handling, diversity re-ranking, explanations, offline
evaluation, reporting, JSON persistence, an API-like facade and a CLI.
Standard library only.
"""
from .api import RecommendationAPI
from .config import EngineConfig
from .models import User, Item, Rating, Event, Recommendation, Explanation
from .store import DataStore
from .pipeline import RecommendationPipeline
from .demo_data import build_demo_store
from .errors import RecommendationError, ValidationError, NotFoundError, DuplicateError
__version__="1.0.0"
__all__=["RecommendationAPI","EngineConfig","User","Item","Rating","Event",
         "Recommendation","Explanation","DataStore","RecommendationPipeline",
         "build_demo_store","RecommendationError","ValidationError",
         "NotFoundError","DuplicateError","__version__"]
