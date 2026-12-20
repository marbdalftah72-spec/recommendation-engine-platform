"""Numeric and collection helpers."""
from __future__ import annotations
import math
from typing import Iterable, Mapping, Sequence

def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, float(value)))

def mean(values: Iterable[float]) -> float:
    vals=list(values); return sum(vals)/len(vals) if vals else 0.0

def variance(values: Iterable[float]) -> float:
    vals=list(values)
    if not vals: return 0.0
    m=mean(vals); return sum((v-m)**2 for v in vals)/len(vals)

def stddev(values: Iterable[float]) -> float:
    return math.sqrt(variance(values))

def normalize_scores(scores: Mapping[str, float]) -> dict[str, float]:
    """Min-max normalize to [0,1]; constant input maps to 1.0."""
    if not scores: return {}
    lo=min(scores.values()); hi=max(scores.values())
    if hi==lo: return {k:1.0 for k in scores}
    return {k:(v-lo)/(hi-lo) for k,v in scores.items()}

def top_k(scores: Mapping[str, float], k: int) -> list[tuple[str, float]]:
    if k<=0: return []
    return sorted(scores.items(), key=lambda kv:(-kv[1], kv[0]))[:k]

def safe_div(a: float, b: float, default: float=0.0) -> float:
    return a/b if b else default

def decay(age_days: float, half_life_days: float=30.0) -> float:
    if half_life_days<=0: raise ValueError("half_life_days must be positive")
    return 0.5 ** (max(0.0, age_days)/half_life_days)

def tokenize(text: str) -> list[str]:
    out=[]; cur=[]
    for ch in text.lower():
        if ch.isalnum(): cur.append(ch)
        elif cur: out.append("".join(cur)); cur=[]
    if cur: out.append("".join(cur))
    return out

def weighted_average(pairs: Sequence[tuple[float, float]]) -> float:
    total=sum(w for _,w in pairs)
    return sum(v*w for v,w in pairs)/total if total else 0.0
