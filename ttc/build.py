import json, glob, unicodedata, re, html
from collections import OrderedDict

BASE = "https://traveltourcare.com"
cases = {}
for f in sorted(glob.glob('ttc/cities_*.json')):
    for k, v in json.load(open('ttc/cities_*.json' if False else f)).items():
        cases[int(k)] = v
ids = {int(k): v for k, v in json.load(open('ttc/country_ids.json')).items()}
countries = json.load(open('ttc/countries_final.json'))

# slug -> cities (keep only terms that actually hold posts)
city_map, dropped_zero = {}, 0
for pid, rows in cases.items():
    slug = ids[pid]
    keep = []
    for name, cslug, cnt in rows:
        if cnt <= 0:
            dropped_zero += 1
            continue
        keep.append((name, cslug, cnt))
    keep.sort(key=lambda r: r[0].lower())
    city_map[slug] = keep

CONT_ORDER = ["Africa", "Asia", "Europe", "North America", "Oceania", "South America"]

def key(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()

tree = OrderedDict((c, OrderedDict()) for c in CONT_ORDER)
for name, slug, cont, region, cnt in countries:
    tree[cont].setdefault(region, []).append({
        "name": name, "slug": slug, "count": cnt,
        "cities": city_map.get(slug, [])
    })

for cont in tree:
    for region in tree[cont]:
        tree[cont][region].sort(key=lambda x: key(x["name"]))

e = lambda s: html.escape(s, quote=True)

n_countries = sum(len(r) for v in tree.values() for r in v.values())
n_regions = sum(len(v) for v in tree.values())
n_cities = sum(len(c["cities"]) for v in tree.values() for r in v.values() for c in r)
n_links = n_countries + n_cities
print("continents", len(tree), "regions", n_regions, "countries", n_countries,
      "cities", n_cities, "internal links", n_links, "dropped zero", dropped_zero)
