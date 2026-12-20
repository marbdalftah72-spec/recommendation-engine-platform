"""Input validation shared by models, store and API."""
from __future__ import annotations
import re
from .errors import ValidationError
_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]{0,127}$")

def validate_id(value, field="id"):
    if not isinstance(value,str) or not _ID.match(value.strip()):
        raise ValidationError(f"{field} must be a non-empty identifier string")
    return value.strip()

def validate_text(value, field="text", max_len=500, allow_empty=False):
    if not isinstance(value,str): raise ValidationError(f"{field} must be a string")
    v=value.strip()
    if not v and not allow_empty: raise ValidationError(f"{field} must not be empty")
    if len(v)>max_len: raise ValidationError(f"{field} exceeds {max_len} characters")
    return v

def validate_rating(value, low=1.0, high=5.0):
    if isinstance(value,bool) or not isinstance(value,(int,float)):
        raise ValidationError("rating must be numeric")
    v=float(value)
    if not (low<=v<=high): raise ValidationError(f"rating must be between {low} and {high}")
    return v

def validate_tags(tags, field="tags"):
    if tags is None: return ()
    if isinstance(tags,str): tags=[t.strip() for t in tags.split(",")]
    try: items=list(tags)
    except TypeError: raise ValidationError(f"{field} must be iterable")
    out=[]
    for t in items:
        v=validate_text(str(t),field,80).lower()
        if v not in out: out.append(v)
    if len(out)>50: raise ValidationError(f"{field} has too many entries")
    return tuple(out)

def validate_k(k, maximum=1000):
    if isinstance(k,bool) or not isinstance(k,int) or not (1<=k<=maximum):
        raise ValidationError(f"k must be an integer between 1 and {maximum}")
    return k

def validate_weight(value, field="weight"):
    if isinstance(value,bool) or not isinstance(value,(int,float)):
        raise ValidationError(f"{field} must be numeric")
    v=float(value)
    if v<0: raise ValidationError(f"{field} must not be negative")
    return v

def validate_timestamp(value):
    if value is None: return None
    if isinstance(value,bool) or not isinstance(value,(int,float)) or value<0:
        raise ValidationError("timestamp must be a non-negative number")
    return float(value)
