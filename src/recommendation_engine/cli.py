"""Command line interface.

Examples:
  python -m recommendation_engine.cli demo
  python -m recommendation_engine.cli recommend --user user-01 --k 5
  python -m recommendation_engine.cli similar --item film-01
  python -m recommendation_engine.cli evaluate --k 5
  python -m recommendation_engine.cli report --format markdown
"""
from __future__ import annotations
import argparse, json, sys
from .api import RecommendationAPI
from .demo_data import build_demo_store
from .store import DataStore

def build_parser():
    parser=argparse.ArgumentParser(prog="recommend",description="Recommendation Engine Platform")
    parser.add_argument("--data",help="JSON data file (defaults to built-in demo catalog)")
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("demo",help="show demo catalog summary and sample recommendations")
    p=sub.add_parser("recommend",help="recommend items for a user")
    p.add_argument("--user",required=True); p.add_argument("--k",type=int,default=10)
    p.add_argument("--strategy",default="hybrid",
                   choices=["hybrid","collaborative","content","popularity","cold_start","fusion"])
    p.add_argument("--category"); p.add_argument("--no-diversify",action="store_true")
    p=sub.add_parser("similar",help="find items similar to an item")
    p.add_argument("--item",required=True); p.add_argument("--k",type=int,default=5)
    p.add_argument("--method",default="content",choices=["content","collaborative"])
    p=sub.add_parser("predict",help="predict a rating")
    p.add_argument("--user",required=True); p.add_argument("--item",required=True)
    p=sub.add_parser("evaluate",help="offline holdout evaluation")
    p.add_argument("--k",type=int,default=5); p.add_argument("--strategy",default="hybrid")
    p=sub.add_parser("report",help="catalog report")
    p.add_argument("--format",default="json",choices=["json","markdown"])
    p=sub.add_parser("export",help="export the catalog to JSON")
    p.add_argument("--output",required=True)
    sub.add_parser("stats",help="catalog statistics")
    sub.add_parser("trending",help="trending items")
    return parser

def main(argv=None):
    args=build_parser().parse_args(argv)
    store=DataStore.load(args.data) if args.data else build_demo_store()
    api=RecommendationAPI(store)
    try:
        if args.command=="demo":
            print(json.dumps(api.health(),indent=2))
            result=api.recommend("user-01",k=5)
            for rec in result["recommendations"]:
                print(f"{rec['rank']}. {rec['title']} [{rec['category']}] score={rec['score']:.3f}")
                for reason in rec["reasons"][:2]: print(f"   - {reason}")
            return 0
        if args.command=="recommend":
            print(json.dumps(api.recommend(args.user,args.k,args.strategy,args.category,not args.no_diversify),indent=2)); return 0
        if args.command=="similar":
            print(json.dumps(api.similar_items(args.item,args.k,args.method),indent=2)); return 0
        if args.command=="predict":
            print(json.dumps(api.predict_rating(args.user,args.item),indent=2)); return 0
        if args.command=="evaluate":
            print(json.dumps(api.evaluate(args.k,args.strategy),indent=2)); return 0
        if args.command=="report":
            print(api.markdown_report() if args.format=="markdown" else json.dumps(api.catalog_report(),indent=2,default=str)); return 0
        if args.command=="export":
            print(json.dumps(api.save(args.output),indent=2)); return 0
        if args.command=="stats":
            print(json.dumps(api.health(),indent=2)); return 0
        if args.command=="trending":
            print(json.dumps(api.trending(),indent=2)); return 0
    except Exception as exc:
        print(f"error: {exc}",file=sys.stderr); return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
