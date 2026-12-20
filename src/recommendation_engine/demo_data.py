"""Deterministic demo catalog: films, books, music and courses."""
from __future__ import annotations
import random
from .models import User, Item, Rating, Event
from .store import DataStore

_CATALOG=[
 ("film-01","The Clockwork Harbor","film",("sci-fi","drama","time"),2019),
 ("film-02","Letters from the North","film",("drama","romance","winter"),2016),
 ("film-03","Orbital Decay","film",("sci-fi","thriller","space"),2021),
 ("film-04","The Last Cartographer","film",("adventure","drama","maps"),2018),
 ("film-05","Midnight Bakery","film",("comedy","romance","food"),2020),
 ("film-06","Signal in the Static","film",("thriller","mystery","radio"),2022),
 ("book-01","A Field Guide to Forests","book",("nature","science","essays"),2015),
 ("book-02","The Algebra of Gardens","book",("math","nature","essays"),2017),
 ("book-03","Empires of Salt","book",("history","trade","maps"),2014),
 ("book-04","Notes on a Small Telescope","book",("science","space","essays"),2020),
 ("book-05","The Winter Archive","book",("mystery","history","winter"),2019),
 ("book-06","How Rivers Remember","book",("nature","history","science"),2021),
 ("music-01","Analog Sunsets","music",("electronic","ambient","retro"),2018),
 ("music-02","Strings over the Valley","music",("classical","strings","calm"),2013),
 ("music-03","Night Drive Frequencies","music",("electronic","synth","night"),2022),
 ("music-04","Folk Songs for Rain","music",("folk","acoustic","rain"),2016),
 ("music-05","Brass and Cedar","music",("jazz","brass","warm"),2019),
 ("music-06","Quiet Machines","music",("ambient","electronic","calm"),2020),
 ("course-01","Statistics from Scratch","course",("math","data","science"),2021),
 ("course-02","Drawing Light and Shadow","course",("art","drawing","design"),2020),
 ("course-03","Systems Thinking Basics","course",("systems","design","data"),2022),
 ("course-04","The Craft of Storytelling","course",("writing","story","art"),2019),
 ("course-05","Maps, Data and Decisions","course",("maps","data","systems"),2023),
 ("course-06","Acoustic Guitar Foundations","course",("music","guitar","acoustic"),2018),
]
_TASTES=[
 ("sci-fi","space","electronic"),("drama","romance","winter"),("nature","science","essays"),
 ("history","maps","mystery"),("ambient","calm","electronic"),("data","math","systems"),
 ("art","design","story"),("folk","acoustic","nature"),
]

def build_demo_store(seed=7):
    rng=random.Random(seed); store=DataStore()
    for item_id,title,category,tags,year in _CATALOG:
        store.add_item(Item(item_id,title,category,tags,f"{title}: a {category} about {', '.join(tags)}.",year,round(rng.uniform(3.2,4.9),1)))
    for index,taste in enumerate(_TASTES,start=1):
        user_id=f"user-{index:02d}"
        store.add_user(User(user_id,f"Demo User {index}",(),taste))
        for item in store.items.values():
            overlap=len(set(item.tags)&set(taste))
            if overlap==0 and rng.random()<0.40: continue
            if rng.random()<0.10: continue
            base=2.6+0.8*overlap+rng.uniform(-0.6,0.6)
            value=max(1.0,min(5.0,round(base*2)/2))
            store.add_rating(Rating(user_id,item.item_id,value,1_700_000_000+rng.randint(0,86400*120)))
            if value>=4.0:
                store.add_event(Event(user_id,item.item_id,"complete",1.0,1_700_000_000+rng.randint(0,86400*30)))
    store.add_user(User("user-new","New Arrival",("film","book"),("sci-fi","mystery")))
    return store
