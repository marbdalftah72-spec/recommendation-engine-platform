"""Reporting: catalog, user and evaluation summaries as dict / Markdown / JSON."""
from __future__ import annotations
import json
from collections import Counter
from .diversity import category_distribution
from .evaluation import intra_list_diversity, coverage

def catalog_report(store):
    stats=store.stats()
    by_category=Counter(i.category for i in store.items.values())
    tag_counts=Counter(t for i in store.items.values() for t in i.tags)
    rating_dist=Counter(int(round(r.value)) for r in store.ratings)
    return {**stats,"items_by_category":dict(sorted(by_category.items())),
            "top_tags":tag_counts.most_common(15),
            "rating_distribution":{str(k):rating_dist.get(k,0) for k in range(1,6)},
            "cold_items":sum(1 for i in store.items if len(store.ratings_for_item(i))<3),
            "cold_users":sum(1 for u in store.users if len(store.ratings_for_user(u))<3)}

def user_report(store,user_id):
    user=store.get_user(user_id); ratings=store.ratings_for_user(user_id)
    liked=[store.items[r.item_id].title for r in ratings if r.value>=4.0]
    return {"user_id":user_id,"display_name":user.display_name,"ratings":len(ratings),
            "mean_rating":(sum(r.value for r in ratings)/len(ratings) if ratings else 0.0),
            "liked":liked,"preferred_categories":list(user.preferred_categories),
            "preferred_tags":list(user.preferred_tags),"seen":len(store.seen_items(user_id))}

def recommendation_report(store,user_id,recommendations):
    ids=[r.item_id for r in recommendations]
    return {"user_id":user_id,"count":len(ids),
            "categories":category_distribution(store,ids),
            "diversity":round(intra_list_diversity(store,ids),4),
            "mean_score":(sum(r.score for r in recommendations)/len(recommendations) if recommendations else 0.0),
            "recommendations":[r.to_dict() for r in recommendations]}

def evaluation_report(metrics,all_recommended=None,catalog_size=0):
    report=dict(metrics)
    if all_recommended is not None and catalog_size:
        report["coverage"]=round(coverage(all_recommended,catalog_size),4)
    return report

def to_markdown(title,report):
    lines=[f"# {title}",""]
    for key,value in report.items():
        if isinstance(value,(dict,list)):
            lines.append(f"## {key}"); lines.append("")
            lines.append("```json"); lines.append(json.dumps(value,indent=2,default=str)); lines.append("```"); lines.append("")
        else:
            lines.append(f"- **{key}**: {value}")
    return "\n".join(lines).strip()+"\n"

def to_json(report):
    return json.dumps(report,indent=2,default=str,sort_keys=True)
