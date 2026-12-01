import json, glob, unicodedata, re, html
from collections import OrderedDict

BASE = "https://traveltourcare.com"
cases = {}
for f in sorted(glob.glob('ttc/cities_*.json')):
    for k, v in json.load(open(f)).items():
        cases[int(k)] = v
ids = {int(k): v for k, v in json.load(open('ttc/country_ids.json')).items()}
countries = json.load(open('ttc/countries_final.json'))

city_map, dropped_zero, dropped_list = {}, 0, []
for pid, rows in cases.items():
    slug = ids[pid]
    keep = []
    for name, cslug, cnt in rows:
        if cnt <= 0:
            dropped_zero += 1; dropped_list.append("%s/%s" % (slug, cslug)); continue
        keep.append((name, cslug, cnt))
    keep.sort(key=lambda r: r[0].lower())
    city_map[slug] = keep

CONT_ORDER = ["Africa", "Asia", "Europe", "North America", "Oceania", "South America"]
def key(s): return unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode().lower()
def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

tree = OrderedDict((c, OrderedDict()) for c in CONT_ORDER)
for name, slug, cont, region, cnt in countries:
    tree[cont].setdefault(region, []).append(
        {"name": name, "slug": slug, "count": cnt, "cities": city_map.get(slug, [])})
for cont in tree:
    for region in tree[cont]:
        tree[cont][region].sort(key=lambda x: key(x["name"]))

e = lambda s: html.escape(s, quote=True)

# ---------------- subject hubs (all verified by direct fetch) ----------------
HUBS = [
 ("Travel Intelligence", "travel-intelligence", "How to read a destination before you arrive: geography, climate, transport, culture and the judgement that comes from holding them together."),
 ("Destination Guides", "destination-guides", "The eleven layers of destination intelligence, and the eight-region framework for orienting yourself before you research a country."),
 ("Travel Planning", "travel-planning", "Turning research into an itinerary: timing, route logic and the constraints that decide how a trip actually works."),
 ("Travel Safety", "travel-safety", "Specific, proportionate safety guidance \u2014 what the real risks are, and what actually reduces them."),
 ("Travel Wellness", "travel-wellness", "Altitude, water, vaccination, pharmacy access and the health questions worth answering before departure."),
 ("Culture & Heritage", "culture", "Etiquette, observance and the unwritten rules that make the difference between a respectful visitor and an oblivious one."),
 ("Eco Parks", "eco-parks", "Conservation-first travel in practice: protected landscapes and the visitor behaviour they depend on."),
 ("Botanical Gardens", "botanical-gardens", "Living collections, herbaria and seed banks \u2014 why documented plants matter and how to visit them well."),
]

# ---------------- directory ----------------
parts = []
for cont in CONT_ORDER:
    regions = tree[cont]
    if not regions: continue
    ccount = sum(len(r) for r in regions.values())
    ccount_cities = sum(len(c["cities"]) for r in regions.values() for c in r)
    parts.append('<section class="ttc-cont" id="ttc-c-%s" data-cont="%s">' % (slugify(cont), e(cont)))
    parts.append('<h2 class="ttc-h2"><span class="ttc-h2-t">%s</span>'
                 '<span class="ttc-h2-c">%d countries \u00b7 %d destinations</span></h2>'
                 % (e(cont), ccount, ccount_cities))
    for region in sorted(regions, key=key):
        cs = regions[region]
        parts.append('<h3 class="ttc-h3" id="ttc-r-%s">%s</h3>' % (slugify(cont + '-' + region), e(region)))
        parts.append('<div class="ttc-grid">')
        for c in cs:
            url = "%s/category/%s/" % (BASE, c["slug"])
            parts.append('<article class="ttc-card" data-name="%s" data-country="%s" data-region="%s" data-cont="%s" data-cities="%d">'
                         % (e(c["name"].lower()), e(c["name"].lower()), e(region.lower()), e(cont.lower()), len(c["cities"])))
            parts.append('<h4 class="ttc-card-h"><a class="ttc-a" href="%s">%s</a></h4>' % (e(url), e(c["name"])))
            parts.append('<p class="ttc-meta">%d article%s</p>' % (c["count"], "" if c["count"] == 1 else "s"))
            if c["cities"]:
                parts.append('<ul class="ttc-cities">')
                for name, cslug, cnt in c["cities"]:
                    parts.append('<li><a class="ttc-a" href="%s/category/%s/%s/">%s</a></li>'
                                 % (BASE, e(c["slug"]), e(cslug), e(name)))
                parts.append('</ul>')
            parts.append('</article>')
        parts.append('</div>')
    parts.append('</section>')
DIRECTORY = "\n".join(parts)

# ---------------- nav counts ----------------
nav = []
for cont in CONT_ORDER:
    regions = tree[cont]
    if not regions: continue
    n = sum(len(r) for r in regions.values())
    nav.append('<a class="ttc-chip" href="#ttc-c-%s">%s <span class="ttc-chip-n">%d</span></a>' % (slugify(cont), e(cont), n))
QUICKNAV = "\n".join(nav)

hub_html = "\n".join(
 '<li class="ttc-hub"><a class="ttc-a" href="%s/%s/"><span class="ttc-hub-t">%s</span></a>'
 '<p class="ttc-hub-d">%s</p></li>' % (BASE, s, e(t), e(d)) for t, s, d in HUBS)

n_countries = sum(len(r) for v in tree.values() for r in v.values())
n_cities = sum(len(c["cities"]) for v in tree.values() for r in v.values() for c in r)
n_regions = sum(len(v) for v in tree.values())

open('ttc/partials.json','w').write(json.dumps({
 "DIRECTORY": DIRECTORY, "QUICKNAV": QUICKNAV, "HUBS": hub_html,
 "n_countries": n_countries, "n_cities": n_cities, "n_regions": n_regions,
 "n_cont": len(tree), "dropped": dropped_list,
}, indent=1))
print("ok", n_countries, n_cities, n_regions, len(dropped_list))
