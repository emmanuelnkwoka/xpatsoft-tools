#!/usr/bin/env python3
"""Stage 3 - relationship mapping + reconciliation analysis.

Classifies the 1,541 category terms, resolves post -> country/city, and reports
the count anomalies that the live /tour-guide/ page gets wrong.
"""
import json
import os
import re
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MERGED = os.path.join(BASE, "merged")

posts = json.load(open(os.path.join(MERGED, "posts.json")))
cats = json.load(open(os.path.join(MERGED, "categories.json")))

by_id = {c["id"]: c for c in cats}
children = defaultdict(list)
for c in cats:
    if c.get("parent"):
        children[c["parent"]].append(c["id"])

TOPICAL_HUBS = {15269, 15270, 15271, 15272, 15273, 15331}
UNCATEGORIZED = 1

top_level = [c for c in cats if not c.get("parent")]
root_geo = [c for c in top_level if c["id"] >= 347 and c["id"] not in TOPICAL_HUBS]
legacy_root = [c for c in top_level if c["id"] < 347]
print("total terms        :", len(cats))
print("top-level terms    :", len(top_level))
print("  legacy (<347)    :", len(legacy_root))
print("  travel countries :", len(root_geo))
print("  topical hubs     :", len([c for c in top_level if c["id"] in TOPICAL_HUBS]))
print("children           :", sum(1 for c in cats if c.get("parent")))
print("max depth          :", max(len(_p) for _p in [([])] ) if False else "")

# depth check
def depth(cid):
    d, cur = 0, cid
    while by_id[cur].get("parent"):
        cur = by_id[cur]["parent"]
        d += 1
        if d > 10:
            break
    return d

print("depth histogram    :", dict(Counter(depth(c["id"]) for c in cats)))

# ---- post -> geo resolution -------------------------------------------------
def classify(cid):
    """Return ('country'|'city'|'legacy'|'hub'|'uncat', root_id)."""
    c = by_id.get(cid)
    if c is None:
        return ("unknown", None)
    if cid == UNCATEGORIZED:
        return ("uncat", None)
    if cid in TOPICAL_HUBS:
        return ("hub", None)
    root = cid
    while by_id[root].get("parent"):
        root = by_id[root]["parent"]
    if root in TOPICAL_HUBS:
        return ("hub", root)
    if root < 347:
        return ("legacy", root)
    return ("country" if root == cid else "city", root)

geo_posts = defaultdict(list)     # country_root_id -> [post ids]
city_posts = defaultdict(list)    # city term id -> [post ids]
no_geo = []
inferred = []                     # posts whose country came from the URL path only
multi_country = []
missing_parent_assign = []        # city term set but country term not set

COUNTRY_SLUGS = {c["slug"]: c["id"] for c in root_geo}

for p in posts:
    kinds = defaultdict(set)
    for cid in p.get("categories", []):
        kind, root = classify(cid)
        if root is not None:
            kinds[kind].add(root)
        if kind == "city":
            city_posts[cid].append(p["id"])
        elif kind == "country":
            geo_posts[root].append(p["id"])

    countries = set(kinds.get("country", set()))
    city_roots = set()
    for cid in p.get("categories", []):
        kind, root = classify(cid)
        if kind == "city":
            city_roots.add(root)

    all_roots = countries | city_roots
    if len(all_roots) > 1:
        multi_country.append((p["id"], sorted(all_roots)))

    # city assigned but its country term missing from the post -> note it
    if city_roots and not (city_roots & countries):
        missing_parent_assign.append((p["id"], sorted(city_roots)))

    if not all_roots:
        # fall back to the URL path; mark as inferred
        path = p["link"].replace("https://traveltourcare.com/", "").strip("/").split("/")
        if path and path[0] in COUNTRY_SLUGS:
            inferred.append((p["id"], path[0], p.get("categories")))
            geo_posts[COUNTRY_SLUGS[path[0]]].append(p["id"])
        else:
            no_geo.append((p["id"], p["link"], p.get("categories")))

print()
print("posts total              :", len(posts))
print("posts w/ geo category    :", len(posts) - len(no_geo) - len(inferred))
print("posts geo inferred (URL) :", len(inferred))
print("posts with NO geo at all :", len(no_geo))
for x in no_geo:
    print("   ", x)
print()
print("posts in >1 country       :", len(multi_country))
for x in multi_country[:15]:
    print("   ", x, [by_id[r]["name"] for r in x[1]])
print()
print("city set but country term missing on post:", len(missing_parent_assign))
for x in missing_parent_assign[:15]:
    print("   post", x[0], "->", [by_id[r]["name"] for r in x[1]])
print()

# ---- reconciliation: term count vs actual posts -----------------------------
print("=== country reconciliation (term count vs distinct posts) ===")
rows = []
for c in root_geo:
    actual = len(set(geo_posts.get(c["id"], [])))
    kids = children.get(c["id"], [])
    rows.append((c["name"], c["slug"], c["id"], c["count"], actual, len(kids)))
rows.sort(key=lambda r: -r[4])
print("countries with posts:", sum(1 for r in rows if r[4]))
print("countries with 0 posts:", sum(1 for r in rows if not r[4]))
mismatch = [r for r in rows if r[3] != r[4]]
print("count != actual:", len(mismatch))
for r in mismatch[:25]:
    print(f"   {r[0][:28]:30} id={r[2]:<5} term_count={r[3]:<4} actual={r[4]:<4} children={r[5]}")

print()
print("=== duplicate city posts (same city term, >1 post) ===")
dups = [(cid, pids) for cid, pids in city_posts.items() if len(pids) > 1]
print("city terms with duplicate posts:", len(dups))
for cid, pids in sorted(dups)[:20]:
    print(f"   {by_id[cid]['name'][:26]:28} id={cid:<5} posts={sorted(pids)}")

print()
print("=== city terms with 0 posts (candidates for duplicate/empty) ===")
zero_kids = [c for c in cats if c.get("parent") and c["id"] not in city_posts]
print(len(zero_kids))
print("=== root geo terms with 0 posts and 0 children ===")
empty = [c for c in root_geo if not geo_posts.get(c["id"]) and not children.get(c["id"])]
print(len(empty), [c["name"] for c in empty][:40])
