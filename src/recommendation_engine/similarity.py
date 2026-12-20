"""Similarity measures over rating / feature vectors."""
from __future__ import annotations
import math
from typing import Mapping
from .utils import mean

def _common(a,b): return [k for k in a if k in b]

def cosine(a: Mapping[str,float], b: Mapping[str,float]) -> float:
    keys=_common(a,b)
    if not keys: return 0.0
    dot=sum(a[k]*b[k] for k in keys)
    na=math.sqrt(sum(a[k]**2 for k in keys)); nb=math.sqrt(sum(b[k]**2 for k in keys))
    return dot/(na*nb) if na and nb else 0.0

def pearson(a: Mapping[str,float], b: Mapping[str,float]) -> float:
    keys=_common(a,b)
    if len(keys)<2: return 0.0
    ma=mean(a[k] for k in keys); mb=mean(b[k] for k in keys)
    num=sum((a[k]-ma)*(b[k]-mb) for k in keys)
    da=math.sqrt(sum((a[k]-ma)**2 for k in keys)); db=math.sqrt(sum((b[k]-mb)**2 for k in keys))
    return num/(da*db) if da and db else 0.0

def jaccard(a, b) -> float:
    sa,sb=set(a),set(b)
    return len(sa&sb)/len(sa|sb) if sa|sb else 0.0

def euclidean_similarity(a: Mapping[str,float], b: Mapping[str,float]) -> float:
    keys=_common(a,b)
    if not keys: return 0.0
    dist=math.sqrt(sum((a[k]-b[k])**2 for k in keys))
    return 1.0/(1.0+dist)

def adjusted_cosine(item_a: Mapping[str,float], item_b: Mapping[str,float], user_means: Mapping[str,float]) -> float:
    keys=_common(item_a,item_b)
    if not keys: return 0.0
    num=sum((item_a[k]-user_means.get(k,0))*(item_b[k]-user_means.get(k,0)) for k in keys)
    da=math.sqrt(sum((item_a[k]-user_means.get(k,0))**2 for k in keys))
    db=math.sqrt(sum((item_b[k]-user_means.get(k,0))**2 for k in keys))
    return num/(da*db) if da and db else 0.0

def overlap_coefficient(a,b) -> float:
    sa,sb=set(a),set(b)
    return len(sa&sb)/min(len(sa),len(sb)) if sa and sb else 0.0
