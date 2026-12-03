#!/usr/bin/env python3
"""Stage 5/6 - build the validated master dataset, the 12 CSVs and the URL audit.

Everything here is derived from the merged REST extraction. Nothing is invented:
where a value is inferred rather than observed it is flagged in `provenance`.
"""
import csv
import json
import os
import re
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MERGED = os.path.join(BASE, "merged")
RAW = os.path.join(BASE, "raw")
DELIV = os.path.join(os.path.dirname(BASE), "deliverables")
os.makedirs(DELIV, exist_ok=True)

SITE = "https://traveltourcare.com"

posts = json.load(open(os.path.join(MERGED, "posts.json")))
cats = json.load(open(os.path.join(MERGED, "categories.json")))
tags = json.load(open(os.path.join(MERGED, "tags.json")))
pages = json.load(open(os.path.join(MERGED, "pages.json")))
taxonomies = json.load(open(os.path.join(RAW, "taxonomies.json")))
types_note = json.load(open(os.path.join(RAW, "types_note.json")))
yoast = json.load(open(os.path.join(RAW, "yoast_samples.json")))

by_id = {c["id"]: c for c in cats}
children = defaultdict(list)
for c in cats:
    if c.get("parent"):
        children[c["parent"]].append(c["id"])

HUBS = {15269, 15270, 15271, 15272, 15273, 15331}
UNCAT = 1

# Root-level "geo" terms that are NOT countries.
NON_COUNTRY_ROOTS = {
    "tokyo-2": "duplicate of Japan>tokyo promoted to the root (root-level copy)",
    "chongqing-2": "duplicate of China>chongqing promoted to the root (root-level copy)",
    "guangzhou-2": "duplicate of China>guangzhou promoted to the root (root-level copy)",
    "kadoma-2": "duplicate of Zimbabwe>kadoma promoted to the root (root-level copy)",
    "sardinia": "Italian region, not a country",
}
# Root terms that are duplicate spellings of a real country; their posts are merged into it.
ALIAS_ROOTS = {"bosnia": "bosnia-and-herzegovina", "korea": "south-korea", "south-korea-2": "south-korea"}
# Root-level duplicate CITY terms -> (country slug, canonical city slug); their posts are merged
# into the canonical city term so the destination is counted once.
DUP_CITY_ROOTS = {"tokyo-2": ("japan", "tokyo"), "chongqing-2": ("china", "chongqing"),
                  "guangzhou-2": ("china", "guangzhou"), "kadoma-2": ("zimbabwe", "kadoma")}

# ---------------------------------------------------------------- region model
REGIONS = {
    "Africa": ["Eastern Africa", "Middle Africa", "Northern Africa", "Southern Africa", "Western Africa"],
    "Asia": ["Central Asia", "Eastern Asia", "South-Eastern Asia", "Southern Asia", "Western Asia"],
    "Europe": ["Eastern Europe", "Northern Europe", "Southern Europe", "Western Europe"],
    "North America": ["Caribbean", "Central America", "Northern America"],
    "South America": ["Andean Region", "Brazil", "Northern South America", "Southern Cone"],
    "Oceania": ["Australia and New Zealand", "Melanesia", "Polynesia"],
}
SLUG_REGION = {}
def reg(region, slugs):
    for s in slugs.split():
        SLUG_REGION[s] = region

reg("Eastern Africa", "ethiopia kenya madagascar malawi mauritius mozambique rwanda seychelles somalia "
    "south-sudan sudan tanzania uganda zambia zimbabwe kadoma-2")
reg("Middle Africa", "angola congo gabon")
reg("Northern Africa", "algeria egypt libya morocco tunisia")
reg("Southern Africa", "botswana lesotho namibia south-africa")
reg("Western Africa", "burkina-faso equatorial-guinea gambia guinea guinea-bissau liberia mali "
    "mauritania senegal sierra-leone togo")
reg("Central Asia", "kazakhstan kyrgyzstan tajikistan turkmenistan uzbekistan")
reg("Eastern Asia", "china japan korea south-korea south-korea-2 hong-kong tokyo-2 chongqing-2 guangzhou-2")
reg("South-Eastern Asia", "cambodia indonesia laos malaysia maldives philippines singapore thailand vietnam")
reg("Southern Asia", "afghanistan bangladesh india iran nepal pakistan sri-lanka")
reg("Western Asia", "armenia azerbaijan bahrain cyprus georgia iraq israel jordan kuwait lebanon oman "
    "qatar saudi-arabia syria turkey united-arab-emirates yemen")
reg("Eastern Europe", "belarus bulgaria czechia hungary moldova poland romania russia slovakia ukraine kosovo")
reg("Northern Europe", "denmark estonia finland iceland ireland latvia lithuania norway sweden united-kingdom")
reg("Southern Europe", "albania andorra bosnia-and-herzegovina croatia greece italy malta montenegro "
    "north-macedonia portugal san-marino serbia slovenia spain sardinia")
reg("Western Europe", "austria belgium france germany liechtenstein luxembourg netherlands switzerland")
reg("Caribbean", "bahamas dominica haiti jamaica saint-lucia trinidad trinidad-and-tobago")
reg("Central America", "costa-rica el-salvador guatemala honduras mexico nicaragua panama")
reg("Northern America", "canada united-states")
reg("Andean Region", "bolivia ecuador peru venezuela")
reg("Brazil", "brazil")
reg("Northern South America", "guyana suriname")
reg("Southern Cone", "argentina chile paraguay uruguay")
reg("Australia and New Zealand", "australia new-zealand")
reg("Melanesia", "papua-new-guinea solomon-islands vanuatu")
reg("Polynesia", "samoa")

REGION_CONTINENT = {r: c for c, rs in REGIONS.items() for r in rs}

# ------------------------------------------------------- classify every term
def root_of(cid):
    cur = cid
    while by_id[cur].get("parent"):
        cur = by_id[cur]["parent"]
    return cur

def kind_of(cid):
    c = by_id[cid]
    if cid == UNCAT:
        return "uncategorized"
    if cid in HUBS:
        return "topical_hub"
    r = root_of(cid)
    if r in HUBS:
        return "topical_hub"
    if r in ALIAS_ROOTS:
        return "country" if r == cid else "city"
    if not c.get("parent") and c["slug"] in DUP_CITY_ROOTS:
        return "dup_city_root"
    if r < 347:
        return "legacy_topic"
    if r == cid:
        return "non_country_root" if c["slug"] in NON_COUNTRY_ROOTS else "country"
    return "city"

term_kind = {c["id"]: kind_of(c["id"]) for c in cats}
DUP_CITY_TARGET = {}
for c in cats:
    if term_kind[c["id"]] == "dup_city_root":
        cslug, kslug = DUP_CITY_ROOTS[c["slug"]]
        parent_term = next(x for x in cats if x["slug"] == cslug and not x.get("parent"))
        kid = next(x for x in cats if x["parent"] == parent_term["id"] and x["slug"] == kslug)
        DUP_CITY_TARGET[c["id"]] = (parent_term["id"], kid["id"])

def archive_url(c):
    """Archive URL exactly as WordPress emits it (no /category/ base)."""
    if c.get("link"):
        return c["link"]
    if not c.get("parent"):
        return f"{SITE}/{c['slug']}/"
    return f"{SITE}/{by_id[c['parent']]['slug']}/{c['slug']}/"

# ------------------------------------------------------- post relationships
post_geo = {}
for p in posts:
    countries, cities = set(), set()
    merged_roots = []
    for cid in p.get("categories", []):
        k = term_kind[cid]
        if k == "country":
            countries.add(cid)
        elif k == "city":
            cities.add(cid)
            countries.add(root_of(cid))
        elif k == "non_country_root":
            countries.add(cid)
        elif k == "dup_city_root":
            country_id, city_id = DUP_CITY_TARGET[cid]
            countries.add(country_id)
            cities.add(city_id)
            merged_roots.append(cid)
    # a city term whose country term was never attached to the post: the country
    # is still a taxonomy fact (parent), so resolve it and flag as inferred
    inferred = False
    explicit = {cid for cid in p.get("categories", []) if term_kind[cid] in ("country", "non_country_root")}
    if countries - explicit:
        inferred = True
    post_geo[p["id"]] = {"countries": sorted(countries), "cities": sorted(cities),
                         "country_inferred": inferred, "merged_roots": sorted(merged_roots)}

direct_posts = defaultdict(set)   # term id -> posts assigned directly to the term
for p in posts:
    for cid_ in p.get("categories", []):
        direct_posts[cid_].add(p["id"])

country_posts = defaultdict(set)
city_posts = defaultdict(set)
for p in posts:
    g = post_geo[p["id"]]
    for c in g["countries"]:
        country_posts[c].add(p["id"])
    for c in g["cities"]:
        city_posts[c].add(p["id"])

root_geo = [c for c in cats if not c.get("parent") and c["id"] >= 347 and c["id"] not in HUBS]
real_countries = None  # computed from countries_out below (alias roots merged)

# ------------------------------------------------------------- destinations
countries_out, destinations_out, exceptions = [], [], []

def canon(slug):
    return ALIAS_ROOTS.get(slug, slug)

# group root terms by canonical country slug (alias roots merge into their country)
groups = {}
for c in root_geo:
    groups.setdefault(canon(c["slug"]), []).append(c)

for key, group in groups.items():
    # primary archive = the root term that directly holds the most posts (ties -> canonical slug);
    # the display name always comes from the canonical country term.
    main = max(group, key=lambda c: (len(country_posts.get(c["id"], ())), c["slug"] == key))
    canon_term = next((c for c in group if c["slug"] == key), group[0])
    n = len(set().union(*[country_posts.get(c["id"], set()) for c in group]))
    kids = sorted([k for c in group for k in children.get(c["id"], [])], key=lambda i: by_id[i]["name"].lower())
    region = SLUG_REGION.get(key)
    continent = REGION_CONTINENT.get(region) if region else None
    if region is None:
        exceptions.append({"type": "unmapped_region", "slug": key, "term_id": main["id"],
                           "detail": "No continent/region assigned in the UN-M49 style model used by the live tour guide."})
    is_country = key not in NON_COUNTRY_ROOTS
    rec = {
        "term_id": canon_term["id"], "name": canon_term["name"], "slug": key,
        "primary_term_id": main["id"],
        "alias_term_ids": [c["id"] for c in group if c["id"] != main["id"]],
        "alias_archive_urls": [archive_url(c) for c in group if c["id"] != main["id"]],
        "wp_reported_count": sum(c["count"] for c in group), "observed_post_count": n,
        "direct_post_count": len(set().union(*[direct_posts.get(c["id"], set()) for c in group])),
        "city_only_posts": sorted(set().union(*[country_posts.get(c["id"], set()) for c in group]) - set().union(*[direct_posts.get(c["id"], set()) for c in group])),
        "child_term_count": len(kids), "children_with_posts": sum(1 for k in kids if city_posts.get(k)),
        "archive_url": archive_url(main), "continent": continent, "region": region,
        "is_country": is_country,
        "exclusion_reason": NON_COUNTRY_ROOTS.get(key),
        "status": "listed" if (is_country and n > 0) else ("excluded_empty" if is_country else "excluded_non_country"),
    }
    countries_out.append(rec)
    if rec["status"] == "listed":
        destinations_out.append({"level": "country", "term_id": main["id"], "name": main["name"],
                                 "slug": key, "archive_url": rec["archive_url"],
                                 "additional_archives": rec["alias_archive_urls"],
                                 "continent": continent, "region": region, "articles": n,
                                 "observed_post_count": n,
                                 "wp_reported_count": rec["wp_reported_count"], "status": "listed"})
countries_out.sort(key=lambda r: r["name"].lower())
destinations_out.sort(key=lambda r: (r["continent"] or "", r["region"] or "", r["name"].lower()))

for c in sorted(cats, key=lambda x: (by_id[x["parent"]]["name"].lower() if x.get("parent") else "", x["name"].lower())):
    if term_kind[c["id"]] != "city":
        continue
    n = len(city_posts.get(c["id"], set()))
    parent = by_id[c["parent"]]
    par = parent["slug"]
    region = SLUG_REGION.get(canon(par))
    rec = {"level": "city", "term_id": c["id"], "name": c["name"], "slug": c["slug"], "parent_id": c["parent"],
           "parent_name": parent["name"], "parent_slug": par, "country_slug": canon(par),
           "wp_reported_count": c["count"],
           "observed_post_count": n, "archive_url": archive_url(c),
           "continent": REGION_CONTINENT.get(region) if region else None, "region": region,
           "status": "listed" if n > 0 else "excluded_empty"}
    destinations_out.append(rec)

group_of = {}
for rec in countries_out:
    for tid in [rec["term_id"], rec.get("primary_term_id")] + rec.get("alias_term_ids", []):
        group_of[tid] = rec["term_id"]
def groups_of(root_ids):
    return sorted({group_of.get(r, r) for r in root_ids})

listed = [d for d in destinations_out if d["status"] == "listed"]
dup_cities = {cid: sorted(pids) for cid, pids in city_posts.items() if len(pids) > 1}
orphan_posts = [p for p in posts if not post_geo[p["id"]]["countries"]]
multi_country = [(p["id"], post_geo[p["id"]]["countries"]) for p in posts if len(post_geo[p["id"]]["countries"]) > 1]

# ------------------------------------------------------------- internal links
# every root term (incl. alias roots) links to the PRIMARY archive of its country group
primary_url = {}
for rec in countries_out:
    for tid in [rec["term_id"], rec.get("primary_term_id")] + rec.get("alias_term_ids", []):
        primary_url[tid] = rec["archive_url"]
primary_id = {}
for rec in countries_out:
    for tid in [rec["term_id"], rec.get("primary_term_id")] + rec.get("alias_term_ids", []):
        primary_id[tid] = rec["term_id"]

internal_links = []
for p in posts:
    g = post_geo[p["id"]]
    for cid in g["countries"]:
        c = by_id[cid]
        target = primary_url.get(cid, archive_url(c))
        internal_links.append({"source_type": "post", "source_id": p["id"], "source_url": p["link"],
                               "target_type": "country_archive", "target_id": primary_id.get(cid, cid),
                               "target_url": target, "relation": "categorised_under",
                               "provenance": ("rest_category_field" if cid in p["categories"] else
                                              "merged_duplicate_root" if any(DUP_CITY_TARGET.get(r, (None,))[0] == cid for r in g["merged_roots"]) else
                                              "inferred_from_city_parent" if g["country_inferred"] else "rest_category_field")})
    # dedupe (post, target) pairs produced by alias roots mapping to the same primary archive
    for cid in g["cities"]:
        c = by_id[cid]
        merged = any(DUP_CITY_TARGET.get(r, (None, None))[1] == cid for r in g["merged_roots"])
        internal_links.append({"source_type": "post", "source_id": p["id"], "source_url": p["link"],
                               "target_type": "city_archive", "target_id": cid,
                               "target_url": archive_url(c), "relation": "categorised_under",
                               "provenance": "merged_duplicate_root" if merged and cid not in p["categories"] else "rest_category_field"})
seen = set()
internal_links = [l for l in internal_links if (l["source_id"], l["target_type"], l["target_id"]) not in seen and not seen.add((l["source_id"], l["target_type"], l["target_id"]))]


HUB_PAGES = {p["link"]: p["title"]["rendered"] for p in pages if p["link"].rstrip("/") != SITE}
for p in posts:
    for cid in p.get("categories", []):
        if term_kind[cid] == "topical_hub" or cid in HUBS:
            hub_slug = by_id[cid]["slug"]
            for link, title in HUB_PAGES.items():
                if link.rstrip("/").endswith("/" + hub_slug):
                    internal_links.append({"source_type": "post", "source_id": p["id"], "source_url": p["link"],
                                           "target_type": "page", "target_id": None, "target_url": link,
                                           "relation": "subject_hub", "provenance": "rest_category_field"})
                    break

# ----------------------------------------------------------------- keywords
kw = {}
def add_kw(term, ktype, source, weight=1):
    k = (term.lower(), ktype)
    if k not in kw:
        kw[k] = {"keyword": term, "type": ktype, "source": source, "weight": 0}
    kw[k]["weight"] += weight

for t in tags:
    add_kw(t["name"], "C", "post_tag taxonomy term", max(1, t["count"]))
for c in cats:
    add_kw(c["name"], "C", "category taxonomy term", max(1, c["count"]))
for d in listed:
    add_kw(d["name"], "D", "geographical entity (destination archive)", max(1, d["observed_post_count"]))
STOP = {"cannabis", "laws", "law", "2026", "in", "the", "a", "and", "of", "to", "weed", "marijuana",
        "guide", "travel", "tourist", "what", "you", "should", "know", "visiting", "how", "get", "buy",
        "buying", "find", "finding", "where", "best", "place", "complete", "tips", "about", "is",
        "illegal", "legal", "medical", "for", "on", "with", "your", "need", "needs", "helpful",
        "heres", "here's", "tourism", "culture", "prices", "nightlife", "legality", "drug", "cbd"}
bigrams = Counter()
for p in posts:
    toks = [tok.strip().lower() for tok in re.split(r"[-\s]+", p["slug"])]
    toks = [tok for tok in toks if len(tok) > 3 and tok not in STOP and not tok.isdigit()]
    for tok in toks:
        add_kw(tok, "B", "post slug token", 1)
    for a, b in zip(toks, toks[1:]):
        bigrams[(a, b)] += 1
for (a, b), n in bigrams.items():
    if n >= 2:
        add_kw(f"{a} {b}", "B", "post slug bigram (>=2 posts)", n)
# Type A: phrases that actually occur in the stored Yoast titles/descriptions of the
# five sampled documents (2 pages + 3 post templates). Weight = number of sampled
# documents in which the phrase occurs.
seo = {"samples": yoast["samples"], "templates": yoast["templates_observed"]}
SEO_PHRASES = ["cannabis laws", "medical cannabis", "cbd regulations", "tourist", "travel guide",
               "travel advice", "travel guidance", "recreational restrictions", "public consumption",
               "best parks", "tourist centers", "heritage sites", "gardens", "travel intelligence",
               "destination intelligence", "responsible tourism", "travel wellness", "conservation",
               "culture", "eco-parks", "botanical gardens", "tour guide", "homepage", "2026"]
for s in yoast["samples"]:
    text = " ".join(str(s.get(k) or "") for k in ("title", "description", "organization_description", "website_description")).lower()
    for phr in SEO_PHRASES:
        if phr in text:
            add_kw(phr, "A", "stored Yoast SEO metadata (title/description of sampled documents)", 1)
# Type E: suggestions derived from the site's own title templates applied to entities that lack that article
parks_posts = {re.sub(r"^best-parks-and-tourist-centers-in-", "", p["slug"]) for p in posts if p["slug"].startswith("best-parks-and-tourist-centers-in-")}
for r in countries_out:
    if not r["is_country"] or r["observed_post_count"] == 0:
        continue
    key = r["slug"].replace("-and-", "-").replace("-", "-")
    has_parks = any(key in pp or pp.startswith(key) for pp in parks_posts)
    if not has_parks:
        add_kw(f"best parks and tourist centers in {r['name']}".lower(), "E",
               "suggested: site's own 'Best Parks and Tourist Centers in {Country}' series has no article for this country", 1)
    if r["child_term_count"] == 0:
        add_kw(f"cannabis in {r['name']}".lower(), "E",
               "suggested: site's own 'Cannabis in {City}' template has no destination-level article for this country", 1)
for r in countries_out:
    if r["is_country"] and r["observed_post_count"] == 0:
        add_kw(f"travel guide to cannabis laws in {r['name']}".lower(), "E",
               "suggested: country term exists but has no published guide", 1)
add_kw("tour guide", "E", "suggested: the /tour-guide/ page title is the bare default 'Tour Guide |'", 1)
keywords_out = sorted(kw.values(), key=lambda r: (r["type"], -r["weight"], r["keyword"]))

# ------------------------------------------------------------- content gaps
gaps = []
for r in countries_out:
    if r["is_country"] and r["observed_post_count"] == 0:
        gaps.append({"gap_type": "country_without_articles", "subject": r["name"], "term_id": r["term_id"],
                     "archive_url": r["archive_url"], "evidence": f"WordPress term count {r['wp_reported_count']}, 0 published posts retrieved",
                     "recommendation": "Publish a country guide or remove/merge the empty term."})
    elif r["is_country"] and r["children_with_posts"] == 0 and r["child_term_count"] == 0:
        gaps.append({"gap_type": "country_without_destinations", "subject": r["name"], "term_id": r["term_id"],
                     "archive_url": r["archive_url"],
                     "evidence": f"{r['observed_post_count']} article(s) but no city child terms exist in the taxonomy",
                     "recommendation": "Add city categories, or accept the country as a single-destination market."})
for d in destinations_out:
    if d["level"] == "city" and d["status"] == "excluded_empty":
        gaps.append({"gap_type": "empty_city_term", "subject": f"{d['parent_name']} > {d['name']}",
                     "term_id": d["term_id"], "archive_url": d["archive_url"],
                     "evidence": "City term exists with 0 published posts",
                     "recommendation": "Likely a duplicate spelling of a populated sibling term; merge or delete."})
for p in orphan_posts:
    gaps.append({"gap_type": "post_without_destination", "subject": p["slug"], "term_id": p["id"],
                 "archive_url": p["link"],
                 "evidence": f"Post is filed only under {', '.join(by_id[c]['name'] for c in p['categories'])}",
                 "recommendation": "Attach a country/city category so the article surfaces in the destination directory."})

# -------------------------------------------------------------- seo gaps
def _sample(sid):
    return next(s for s in yoast["samples"] if s["id"] == sid)
for sid, label in ((20809, "Homepage (/)"), (24050, "Tour Guide (/tour-guide/)")):
    s = _sample(sid)
    if not s.get("description"):
        gaps.append({"gap_type": "missing_meta_description", "subject": label, "term_id": sid,
                     "archive_url": s["url"],
                     "evidence": f"Yoast head title is '{s['title']}' and no meta description is emitted",
                     "recommendation": "Write a 120-155 character meta description and a descriptive SEO title (the current title is the page name plus separator only)."})
    if not s.get("og_title"):
        gaps.append({"gap_type": "missing_open_graph", "subject": label, "term_id": sid, "archive_url": s["url"],
                     "evidence": "yoast_head_json has no og_title/og_description", "recommendation": "Enable Open Graph output in Yoast so shared links render a preview card."})
for s in yoast["samples"]:
    if s["type"] == "post" and not s.get("og_title"):
        gaps.append({"gap_type": "missing_open_graph", "subject": f"post template: {s['kind']}", "term_id": s["id"],
                     "archive_url": s["url"], "evidence": "Sampled post has no og_title/og_description in the Yoast head",
                     "recommendation": "Enable Open Graph output site-wide (applies to all 1,538 posts if the sample is representative)."})
if any(s["type"] == "post" for s in yoast["samples"]):
    gaps.append({"gap_type": "duplicate_meta_description_template", "subject": "all city-guide posts", "term_id": 1303,
                 "archive_url": _sample(1303)["url"],
                 "evidence": "Meta description is a fixed template ('Learn cannabis laws in {City}, {Country} for 2026. Includes ...'); only the place names vary",
                 "recommendation": "Templated descriptions are acceptable but add one destination-specific sentence to avoid near-duplicate snippets across 1,000+ pages."})

# --------------------------------------------------------- stale term counts
# WordPress's category `count` = published posts assigned DIRECTLY to the term (child-term
# posts are not included). Compare like with like, for geographic terms only.
direct_posts = defaultdict(set)
for p_ in posts:
    for cid_ in p_.get("categories", []):
        direct_posts[cid_].add(p_["id"])
GEO_KINDS = {"country", "city", "non_country_root"}
stale_over = [{"term_id": c["id"], "name": c["name"], "slug": c["slug"], "wp_reported_count": c["count"],
                "direct_posts": len(direct_posts.get(c["id"], ()))}
               for c in cats if term_kind[c["id"]] in GEO_KINDS and c["count"] > len(direct_posts.get(c["id"], ()))]
stale_under = [{"term_id": c["id"], "name": c["name"], "slug": c["slug"], "wp_reported_count": c["count"],
                "direct_posts": len(direct_posts[c["id"]])}
               for c in cats if term_kind[c["id"]] in GEO_KINDS and len(direct_posts.get(c["id"], ())) > c["count"]]
for s in stale_over:
    gaps.append({"gap_type": "stale_term_count_high" if s["direct_posts"] else "stale_term_count_no_post",
                 "subject": s["name"], "term_id": s["term_id"],
                 "archive_url": archive_url(by_id[s["term_id"]]),
                 "evidence": (f"WordPress term count is {s['wp_reported_count']} but only {s['direct_posts']} published post(s) are assigned to the term")
                             if s["direct_posts"] else
                             f"WordPress term count is {s['wp_reported_count']} but no published post is assigned to the term",
                 "recommendation": "Recount terms (wp term recount) or delete the term; directories that print term counts will show a wrong number or link to an empty archive."})
for s in stale_under:
    gaps.append({"gap_type": "stale_term_count_low", "subject": s["name"], "term_id": s["term_id"],
                 "archive_url": archive_url(by_id[s["term_id"]]),
                 "evidence": f"{s['direct_posts']} published posts are assigned to the term but WordPress reports count {s['wp_reported_count']}",
                 "recommendation": "Recount terms so the directory shows the right article number."})

# ------------------------------------------------------------ url verification
url_rows = {}
def ensure(url, kind, term_id, name):
    if url not in url_rows:
        url_rows[url] = {"url": url, "type": kind, "term_id": term_id, "name": name,
                         "http_status": "", "verified": False, "method": "",
                         "canonical": "", "redirects_to": "", "notes": ""}

for d in listed:
    ensure(d["archive_url"], "destination_archive", d["term_id"], d["name"])
for r in countries_out:
    if r["status"] != "listed":
        ensure(r["archive_url"], "excluded_archive", r["term_id"], r["name"])
        url_rows[r["archive_url"]]["notes"] = ("Excluded from the directory: country term with no published article." if r["status"] == "excluded_empty"
                                               else f"Excluded from the directory: {r['exclusion_reason']}.")
for d in destinations_out:
    if d["status"] != "listed":
        reason = "empty term (no published post)" if d["observed_post_count"] == 0 else "not listed"
        ensure(d["archive_url"], "excluded_archive", d["term_id"], d["name"])
        url_rows[d["archive_url"]]["notes"] = f"Excluded from the directory: {reason}."
for c in cats:
    k = term_kind[c["id"]]
    if k == "non_country_root":
        ensure(archive_url(c), "excluded_archive", c["id"], c["name"])
        url_rows[archive_url(c)]["notes"] = f"Excluded from the directory: {NON_COUNTRY_ROOTS.get(c['slug'], 'non-country root')}."
    elif k == "dup_city_root":
        ensure(archive_url(c), "excluded_archive", c["id"], c["name"])
        url_rows[archive_url(c)]["notes"] = f"Duplicate of {DUP_CITY_ROOTS[c['slug']][0]} > {DUP_CITY_ROOTS[c['slug']][1]}; posts merged into the canonical city term."
    elif k == "country" and c["slug"] in ALIAS_ROOTS:
        ensure(archive_url(c), "alias_archive", c["id"], c["name"])
        url_rows[archive_url(c)]["notes"] = f"Alias root of {ALIAS_ROOTS[c['slug']]}; posts counted under the primary country archive."
for p in pages:
    ensure(p["link"], "page", p["id"], p["title"]["rendered"])
for u in url_rows.values():
    u["method"] = "derived_from_taxonomy_permalink_pattern"
    if not u["notes"]:
        u["notes"] = "No /category/ base in path (verified site-wide permalink structure)."

# ------------------------------------------------------------------ CSV writers
def wcsv(name, rows, fields=None):
    path = os.path.join(DELIV, name)
    if not rows:
        raise SystemExit(f"refusing to write empty CSV: {name}")
    fields = fields or list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        wr.writeheader()
        for r in rows:
            wr.writerow(r)
    return path

sitemap_text = open(os.path.join(RAW, "sitemap_index.txt"), encoding="utf-8").read()
sitemaps = [{"sitemap_url": m.group(1), "lastmod": m.group(2)}
            for m in re.finditer(r"(https://traveltourcare\.com/[\w-]+\.xml)(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})", sitemap_text)]
assert len(sitemaps) == 19, len(sitemaps)

cat_rows = []
for c in sorted(cats, key=lambda x: x["id"]):
    k = term_kind[c["id"]]
    cat_rows.append({"id": c["id"], "name": c["name"], "slug": c["slug"], "parent": c.get("parent", 0),
                     "parent_name": by_id[c["parent"]]["name"] if c.get("parent") else "",
                     "taxonomy": "category", "kind": k,
                     "wp_reported_count": c["count"],
                     "observed_post_count": len(country_posts.get(c["id"], set()) | city_posts.get(c["id"], set())),
                     "depth": 1 if c.get("parent") else 0,
                     "archive_url": archive_url(c),
                     "listed_in_directory": "yes" if (k in ("country", "city") and (country_posts.get(c["id"]) or city_posts.get(c["id"]))) else "no",
                     "rest_link_captured": "yes" if c.get("link") else "no"})
wcsv("categories.csv", cat_rows)

wcsv("tags.csv", [{"id": t["id"], "name": t["name"], "slug": t["slug"], "taxonomy": "post_tag",
                   "wp_reported_count": t["count"],
                   "pattern": "destination_template" if re.match(r"^(Weed|Cannabis|cannabis laws|CBD legality|drug laws|weed prices|nightlife weed|marijuana culture|weed tourism|tourist safety) ", t["name"]) else "editorial"}
                  for t in sorted(tags, key=lambda x: x["id"])])

wcsv("taxonomies.csv", [{"name": k, "label": v.get("name"), "description": (v.get("description") or "")[:300],
                         "hierarchical": "yes" if v.get("hierarchical") else "no",
                         "types": ",".join(v.get("types", [])), "rest_base": v.get("rest_base"),
                         "terms_captured": len(cats) if k == "category" else (len(tags) if k == "post_tag" else 0)}
                        for k, v in taxonomies.items()])

post_rows = []
for p in sorted(posts, key=lambda x: x["id"]):
    g = post_geo[p["id"]]
    post_rows.append({"id": p["id"], "date": p["date"], "modified": p.get("modified", ""),
                      "link": p["link"], "slug": p["slug"],
                      "title": p.get("title", ""),
                      "category_ids": ";".join(map(str, p.get("categories", []))),
                      "category_names": ";".join(by_id[c]["name"] for c in p.get("categories", [])),
                      "country_ids": ";".join(map(str, g["countries"])),
                      "country_group_ids": ";".join(map(str, groups_of(g["countries"]))),
                      "country_names": ";".join(by_id[c]["name"] for c in g["countries"]),
                      "city_ids": ";".join(map(str, g["cities"])),
                      "city_names": ";".join(by_id[c]["name"] for c in g["cities"]),
                      "country_inferred": "yes" if g["country_inferred"] else "no",
                      "merged_from_duplicate_roots": ";".join(map(str, g["merged_roots"])),
                      "tag_ids": ";".join(map(str, p.get("tags", []))) or "",
                      "path_depth": len([s for s in p["link"].replace(SITE + "/", "").strip("/").split("/") if s])})
wcsv("posts.csv", post_rows)

wcsv("pages.csv", [{"id": p["id"], "date": p["date"], "modified": p.get("modified", ""), "link": p["link"],
                    "title": p["title"]["rendered"], "template_hint": "hub_page" if p["id"] >= 12389 else "core_page",
                    "category_ids": ";".join(map(str, p.get("categories", []))) or "",
                    "tag_ids": ";".join(map(str, p.get("tags", []))) or ""} for p in sorted(pages, key=lambda x: x["id"])])

sitemap_urls = []
for s in sitemaps:
    sitemap_urls.append({"sitemap": s["sitemap_url"], "lastmod": s["lastmod"], "url": s["sitemap_url"],
                         "url_type": "sitemap", "source": "sitemap_index.xml"})
for p in pages:
    sitemap_urls.append({"sitemap": "page-sitemap.xml", "lastmod": p.get("modified", ""), "url": p["link"],
                         "url_type": "page", "source": "wp-json/wp/v2/pages"})
for p in posts:
    sitemap_urls.append({"sitemap": "post-sitemap.xml", "lastmod": p.get("modified", p["date"]), "url": p["link"],
                         "url_type": "post", "source": "wp-json/wp/v2/posts"})
for d in listed:
    sitemap_urls.append({"sitemap": "category-sitemap.xml", "lastmod": "", "url": d["archive_url"],
                         "url_type": "destination_archive", "source": "wp-json/wp/v2/categories (derived permalink)"})
wcsv("sitemap-urls.csv", sitemap_urls)

geo_rows = []
for d in destinations_out:
    geo_rows.append({"entity_type": d["level"], "term_id": d["term_id"], "name": d["name"], "slug": d["slug"],
                     "parent_id": d.get("parent_id", 0), "parent_name": d.get("parent_name", ""),
                     "continent": d["continent"] or "", "region": d["region"] or "",
                     "archive_url": d["archive_url"], "articles": d["observed_post_count"],
                     "wp_reported_count": d["wp_reported_count"],
                     "listed": "yes" if d["status"] == "listed" else "no"})
wcsv("geographical-entities.csv", geo_rows)

wcsv("country-destinations.csv", [{"continent": r["continent"] or "", "region": r["region"] or "",
                                   "country": r["name"], "country_slug": r["slug"], "term_id": r["term_id"],
                                   "archive_url": r["archive_url"], "articles": r["observed_post_count"],
                                   "wp_reported_count": r["wp_reported_count"],
                                   "city_terms": r["child_term_count"],
                                   "cities_with_articles": r["children_with_posts"],
                                   "status": r["status"],
                                   "exclusion_reason": r["exclusion_reason"] or ""}
                                  for r in countries_out])

wcsv("keywords.csv", [{"keyword": k["keyword"], "type": k["type"], "type_label":
                       {"A": "A - stored SEO metadata", "B": "B - content (post slug tokens)",
                        "C": "C - taxonomy term", "D": "D - geographical entity",
                        "E": "E - suggested / gap-derived"}[k["type"]],
                       "source": k["source"], "weight": k["weight"]} for k in keywords_out])

wcsv("internal-links.csv", internal_links)

audit_rows = []
for u in url_rows.values():
    audit_rows.append(dict(u))
wcsv("url-audit.csv", audit_rows)

wcsv("content-gaps.csv", gaps)

# --------------------------------------------------------------- master json
master = {
    "site_metadata": {
        "name": "TravelTourCare", "url": SITE,
        "platform": "WordPress + Astra theme + Elementor + Yoast SEO Premium",
        "rest_api": SITE + "/wp-json/wp/v2",
        "extracted_at": "2026-12-02",
        "extraction_method": "Public WordPress REST API (read-only) + sitemap_index.xml. No authentication used, no content modified.",
        "permalink_structure": "No /category/ base. Country archives /{country}/, city archives /{country}/{city}/, posts /{country}/{city}/{slug}/ or /{country}/{slug}/.",
        "seo_head": seo,
        "seo_templates": yoast["templates_observed"],
    },
    "totals": {
        "posts": len(posts), "pages": len(pages), "categories": len(cats),
        "category_top_level": sum(1 for c in cats if not c.get("parent")),
        "category_children": sum(1 for c in cats if c.get("parent")),
        "tags_captured": len(tags), "sitemaps": len(sitemaps),
        "countries_total_terms": len(root_geo), "real_countries": sum(1 for r in countries_out if r["is_country"]),
        "duplicate_roots_merged": len(ALIAS_ROOTS) + len(DUP_CITY_ROOTS),
        "countries_with_articles": sum(1 for r in countries_out if r["is_country"] and r["observed_post_count"]),
        "destinations_listed": len(listed),
        "country_destinations": sum(1 for d in listed if d["level"] == "country"),
        "city_destinations": sum(1 for d in listed if d["level"] == "city"),
        "internal_links": len(internal_links), "keywords": len(keywords_out),
        "content_gaps": len(gaps), "city_terms_with_duplicate_posts": len(dup_cities),
        "posts_without_destination": len(orphan_posts),
        "live_tour_guide_claims": {"continents": 6, "regions": 24, "countries": 151, "destination_archives": 1107},
    },
    "sitemaps": sitemaps,
    "posts": [{"id": p["id"], "date": p["date"], "modified": p.get("modified"),
               "link": p["link"], "slug": p["slug"], "title": p.get("title"),
               "categories": p.get("categories", []), "tags": p.get("tags", []),
               "countries": post_geo[p["id"]]["countries"], "country_groups": groups_of(post_geo[p["id"]]["countries"]),
               "cities": post_geo[p["id"]]["cities"],
               "country_inferred": post_geo[p["id"]]["country_inferred"],
               "merged_from_duplicate_roots": post_geo[p["id"]]["merged_roots"]}
              for p in sorted(posts, key=lambda x: x["id"])],
    "pages": [{"id": p["id"], "date": p["date"], "modified": p.get("modified"), "link": p["link"],
               "title": p["title"]["rendered"], "categories": p.get("categories", []),
               "tags": p.get("tags", [])} for p in sorted(pages, key=lambda x: x["id"])],
    "categories": [{"id": c["id"], "name": c["name"], "slug": c["slug"], "parent": c.get("parent", 0),
                    "wp_reported_count": c["count"], "kind": term_kind[c["id"]],
                    "archive_url": archive_url(c), "link": c.get("link")} for c in sorted(cats, key=lambda x: x["id"])],
    "tags": [{"id": t["id"], "name": t["name"], "slug": t["slug"], "wp_reported_count": t["count"]}
             for t in sorted(tags, key=lambda x: x["id"])],
    "other_taxonomies": taxonomies,
    "geo_entities": geo_rows,
    "countries": countries_out,
    "regions": [{"region": r, "continent": c, "countries": sum(1 for x in countries_out if x["region"] == r and x["is_country"]),
                 "articles": sum(x["observed_post_count"] for x in countries_out if x["region"] == r and x["is_country"])}
                for c, rs in REGIONS.items() for r in rs],
    "continents": [{"continent": c, "regions": rs,
                    "countries": sum(1 for x in countries_out if x["continent"] == c and x["is_country"] and x["observed_post_count"]),
                    "articles": sum(x["observed_post_count"] for x in countries_out if x["continent"] == c and x["is_country"])}
                   for c, rs in REGIONS.items()],
    "destinations": destinations_out,
    "keywords": keywords_out,
    "internal_links": internal_links,
    "url_verification": audit_rows,
    "exceptions": exceptions + [
        {"type": "duplicate_city_terms", "count": len(dup_cities),
         "detail": "City terms carrying more than one published article. Article counts therefore exceed destination counts.",
         "examples": [{"city": by_id[cid]["name"], "term_id": cid, "posts": pids} for cid, pids in list(sorted(dup_cities.items()))[:25]]},
        {"type": "posts_without_destination", "count": len(orphan_posts),
         "detail": "Posts filed only under legacy cannabis-topic categories, topical hubs, or Uncategorized, so they belong to no country or city archive.",
         "examples": [{"id": p["id"], "link": p["link"], "categories": [by_id[c]["name"] for c in p["categories"]]} for p in orphan_posts[:50]]},
        {"type": "posts_in_multiple_countries", "count": len(multi_country),
         "detail": "Posts assigned to more than one country-level term; counted once per country in the audit.",
         "examples": [{"id": i, "countries": [by_id[c]["name"] for c in cs]} for i, cs in multi_country]},
        {"type": "city_without_country_on_post", "count": sum(1 for p in posts if post_geo[p["id"]]["country_inferred"]),
         "detail": "Posts assigned a city term but not its parent country term. The country is resolved from the taxonomy parent chain and marked inferred."},
        {"type": "duplicate_root_terms_merged", "count": len(ALIAS_ROOTS) + len(DUP_CITY_ROOTS),
         "detail": "Alias roots (bosnia, korea, south-korea-2) are merged into their country; duplicate city roots (tokyo-2, chongqing-2, guangzhou-2, kadoma-2) are merged into the canonical city term. Posts are counted once; the duplicate archives are listed in url-audit.csv as excluded/alias archives.",
         "posts_affected": [{"id": p["id"], "merged_roots": post_geo[p["id"]]["merged_roots"]} for p in posts if post_geo[p["id"]]["merged_roots"]]},
        {"type": "misparented_terms", "count": 2,
         "detail": "Trinidad and Tobago (15343) is a child of Spain (1438), so its archive resolves to /spain/trinidad-and-tobago/; trinidad-trinidad (15285) is a child of Trinidad (1524)."},
        {"type": "tags_enumeration_truncated", "count": len(tags),
         "detail": "The post_tag taxonomy holds roughly 10 templated tags per destination (an estimated 11,000+ terms). The REST API caps at 100 terms per page; 4 pages (397 terms, ids 73-1976) were captured before the enumeration was stopped. Tag coverage is therefore partial and NOT complete."},
        {"type": "no_search_console_data", "count": 0,
         "detail": "No Google Search Console, analytics or ranking data was available or used. No query volume, impression or position figures are claimed anywhere in this package."},
        {"type": "no_per_post_yoast_focus_keyword", "count": 0,
         "detail": "Per-post Yoast focus keywords are not exposed by the public REST API. Type A keywords are limited to the site-level SEO metadata captured from the REST types endpoint."},
        {"type": "stale_term_counts", "count": len(stale_over) + len(stale_under),
         "detail": "Terms whose WordPress count disagrees with the number of published posts actually carrying them (stale counters after edits).",
         "count_higher_than_posts": stale_over, "count_lower_than_posts": stale_under},
        {"type": "wp_count_semantics", "count": 0,
         "detail": "wp_reported_count is the term count returned by the REST API. It equals the number of published posts assigned DIRECTLY to the term and does not include posts in child terms (verified: 1,408 of 1,411 geographic terms agree exactly; Kalmunai, Fethiye and Ratnapura have stale counters). observed_post_count on a country = distinct posts assigned to the country term or to any of its city terms, i.e. what the country archive page actually lists. The live /tour-guide/ page prints wp_reported_count, so it under-reports articles for countries where a post carries only a city term."},
    ],
}

json.dump(master, open(os.path.join(DELIV, "traveltourcare-master-data.json"), "w"), indent=1)
json.dump({"listed": listed, "countries": countries_out, "regions": master["regions"],
           "continents": master["continents"], "pages": master["pages"],
           "totals": master["totals"], "gaps": gaps, "dup_cities": {str(k): v for k, v in dup_cities.items()},
           "audit": audit_rows, "exceptions": master["exceptions"], "keywords": keywords_out},
          open(os.path.join(BASE, "model.json"), "w"), indent=1)

t = master["totals"]
for k, v in t.items():
    print(f"{k:32} {v}")
print("\nCSVs written:", len([f for f in os.listdir(DELIV) if f.endswith(".csv")]))
print("url audit rows:", len(audit_rows))
print("gaps:", len(gaps), "internal links:", len(internal_links), "keywords:", len(keywords_out))
print("continents:", [(c["continent"], c["countries"], c["articles"]) for c in master["continents"]])
print("unmapped regions:", [e["slug"] for e in exceptions if e["type"] == "unmapped_region"])
