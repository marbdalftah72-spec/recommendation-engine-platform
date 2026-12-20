"""Human-readable explanations for recommendations."""
from __future__ import annotations
from .models import Explanation

def explain_recommendation(store,user_id,item_id,components=None):
    user=store.get_user(user_id); item=store.get_item(item_id)
    components=components or {}; reasons=[]
    liked=[r for r in store.ratings_for_user(user_id) if r.value>=4.0]
    shared_tags=set(item.tags)
    for rating in liked:
        other=store.items.get(rating.item_id)
        if other and set(other.tags)&shared_tags:
            reasons.append(f"Shares tags {sorted(set(other.tags)&shared_tags)} with {other.title}, which you rated {rating.value:.0f}")
            break
    if item.category in user.preferred_categories:
        reasons.append(f"Matches your preferred category: {item.category}")
    overlap=sorted(set(item.tags)&set(user.preferred_tags))
    if overlap: reasons.append(f"Matches your preferred tags: {', '.join(overlap)}")
    ratings=store.ratings_for_item(item_id)
    if ratings:
        avg=sum(r.value for r in ratings)/len(ratings)
        reasons.append(f"Rated {avg:.1f} on average by {len(ratings)} people")
    else:
        reasons.append("New in the catalog, shown for discovery")
    if components:
        best=max(components,key=lambda name:components[name])
        reasons.append(f"Strongest signal: {best} ({components[best]:.2f})")
    summary=f"{item.title} is recommended because " + (reasons[0].lower() if reasons else "it fits your profile")
    return Explanation(item_id=item_id,summary=summary,reasons=reasons,components=dict(components))
