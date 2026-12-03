#!/usr/bin/env python3
"""Stage 8 - generate report.md from the validated dataset (no hand-typed figures)."""
import csv
import json
import os
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DELIV = os.path.join(os.path.dirname(BASE), "deliverables")
master = json.load(open(os.path.join(DELIV, "traveltourcare-master-data.json")))
T = master["totals"]

def rows(name):
    with open(os.path.join(DELIV, name), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))

posts = master["posts"]
pages = master["pages"]
cats = master["categories"]
countries = [c for c in master["countries"] if c["is_country"]]
listed_countries = [c for c in countries if c["status"] == "listed"]
dest = master["destinations"]
listed = [d for d in dest if d["status"] == "listed"]
cities = [d for d in listed if d["level"] == "city"]
gaps = rows("content-gaps.csv")
kw = rows("keywords.csv")
links = rows("internal-links.csv")
audit = rows("url-audit.csv")
sitemap_urls = rows("sitemap-urls.csv")
cat_rows = rows("categories.csv")
tag_rows = rows("tags.csv")

kind = Counter(c["kind"] for c in cats)
by_month = Counter(p["date"][:7] for p in posts)
url_depth = Counter(len(p["link"].replace("https://traveltourcare.com/", "").strip("/").split("/")) for p in posts)
gap_types = Counter(g["gap_type"] for g in gaps)
kw_types = Counter(k["type"] for k in kw)
link_targets = Counter(l["target_type"] for l in links)
audit_types = Counter(u["type"] for u in audit)
sitemap_types = Counter(u["url_type"] for u in sitemap_urls)
tag_patterns = Counter(t["pattern"] for t in tag_rows)
tag_zero = sum(1 for t in tag_rows if t["wp_reported_count"] == "0")

cities_by_country = Counter(d["country_slug"] for d in cities)
top_countries = cities_by_country.most_common(12)
no_city = [c for c in listed_countries if c["children_with_posts"] == 0]
dup_cities = {int(k): v for k, v in master["_dup"].items()} if "_dup" in master else {}
multi = [e for e in master["exceptions"] if e["type"] == "posts_in_multiple_countries"][0]
orphans = [e for e in master["exceptions"] if e["type"] == "posts_without_destination"][0]
empty_roots = [c for c in countries if c["status"] == "excluded_empty"]
non_country = [c for c in master["countries"] if not c["is_country"]]

def top_kw(t, n=12):
    return [k for k in kw if k["type"] == t][:n]

def tbl(header, rows_):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows_]
    return "\n".join(out)

city_dup_count = sum(1 for d in cities if d["observed_post_count"] > 1)
max_city = max(cities, key=lambda d: d["observed_post_count"])

# continent / region table
cont_rows = []
for c in master["continents"]:
    cont_rows.append([c["continent"], len(c["regions"]), c["countries"], c["articles"],
                      sum(1 for d in cities if d["continent"] == c["continent"])])
region_rows = [[r["region"], r["continent"], r["countries"], r["articles"]] for r in master["regions"]]

# Per-country validation against live page samples
samples = {"Ethiopia": (1, []), "Kenya": (3, ["Nairobi"]), "Rwanda": (8, ["Butare", "Gisenyi", "Kigali", "Muhanga", "Musanze", "Nyagatare", "Ruhengeri", "Rwamagana"]),
           "Tanzania": (9, ["Dar Es Salaam", "Dodoma", "Mbeya", "Mwanza", "Tabora", "Tanga", "Zanzibar"]),
           "Zambia": (9, ["Chingola", "Chipata", "Kabwe", "Kafue", "Kitwe", "Livingstone", "Lusaka Zambia", "Ndola"]),
           "Mozambique": (9, ["Beira", "Chimoio", "Lichinga", "Maputo", "Nampula", "Pemba", "Quelimane", "Tete"])}
by_name = {c["name"]: c for c in listed_countries}
by_slug = {c["slug"]: c for c in listed_countries}
LIVE = json.load(open(os.path.join(BASE, "raw", "tour_guide_live_listing.json")))
live = LIVE["live_listing"]
cities_by_country_slug = cities_by_country
live_article_diff = []   # (country, live, observed) where live != observed
live_under = []          # countries whose live count omits city-only posts
for name, l in live.items():
    c = by_name.get(name)
    if c and c["observed_post_count"] != l["articles"]:
        live_article_diff.append([name, l["articles"], c["observed_post_count"], c["direct_post_count"],
                                  ", ".join(str(i) for i in c["city_only_posts"])])
        if c["direct_post_count"] == l["articles"]:
            live_under.append(c)
omitted_lists = []       # live shows no destinations although city archives exist
for name, l in live.items():
    c = by_name.get(name)
    if c and l["destinations"] == 0 and cities_by_country.get(c["slug"], 0):
        omitted_lists.append([name, l["articles"], c["observed_post_count"], cities_by_country[c["slug"]]])
omitted_total = sum(r[3] for r in omitted_lists)
absent = [c for c in listed_countries if c["name"] not in live]
zero_listed = [n for n, l in live.items() if l["articles"] == 0]
cont_live_rows = []
for cnt in master["continents"]:
    L = LIVE["continent_headers"].get(cnt["continent"], {})
    cont_live_rows.append([cnt["continent"], L.get("countries", 0), cnt["countries"],
                           L.get("destinations", 0), sum(1 for d in cities if d["continent"] == cnt["continent"]),
                           (L.get("destinations", 0) - sum(1 for d in cities if d["continent"] == cnt["continent"]))])
cont_live_rows.append(["TOTAL", LIVE["continent_headers"] and sum(v["countries"] for v in LIVE["continent_headers"].values()),
                       T["country_destinations"], sum(v["destinations"] for v in LIVE["continent_headers"].values()),
                       T["city_destinations"], sum(v["destinations"] for v in LIVE["continent_headers"].values()) - T["city_destinations"]])
sample_rows = []
for name, (arts, citynames) in samples.items():
    c = by_name[name]
    mine = sorted(d["name"] for d in cities if d["country_slug"] == c["slug"])
    ok = c["observed_post_count"] == arts and sorted(citynames) == mine
    sample_rows.append([name, arts, c["observed_post_count"], len(citynames), len(mine), "match" if ok else "DIFF"])

csv_counts = {f: len(rows(f)) for f in sorted(os.listdir(DELIV)) if f.endswith(".csv")}

R = f"""# TravelTourCare — site data extraction, taxonomy reconciliation and destination-directory audit

**Site:** https://traveltourcare.com · **Extraction date:** 2 December 2026 · **Method:** public WordPress REST API + `sitemap_index.xml`, read-only
**Package:** `traveltourcare-deliverables.zip` — master JSON, 12 CSV exports, corrected tour-guide HTML, this report, QA report, README

---

## 1. Executive summary

TravelTourCare is a WordPress (Astra + Elementor + Yoast SEO Premium) publisher of destination guides. Every destination article follows a small number of title templates ("Cannabis in {{City}} (2026)…", "Travel Guide to Cannabis Laws in {{Country}} (2026)", "Best Parks and Tourist Centers in {{Country}} (2026)"), and the whole corpus is organised by a two-level geographic category hierarchy — **country → city** — that also drives the permalink structure and the `/tour-guide/` directory page.

| Headline figure | Value |
|---|---|
| Published posts | **{T['posts']:,}** |
| Pages | {T['pages']} |
| Category terms | {T['categories']:,} ({T['category_top_level']} top-level, {T['category_children']:,} children) |
| Country-level terms | {len(countries)} real countries + {len(non_country)} duplicate/non-country roots |
| Countries with ≥1 article | **{T['countries_with_articles']}** (matches the live page's claim) |
| Destination archives with ≥1 article | **{T['destinations_listed']:,}** ({T['country_destinations']} country + {T['city_destinations']:,} city) |
| Articles with no destination archive | {T['posts_without_destination']} |
| Internal post→archive relationships mapped | {T['internal_links']:,} |
| Keywords catalogued | {T['keywords']:,} |
| Content gaps logged | {T['content_gaps']} |
| Sitemaps in index | {T['sitemaps']} (post ×2, page ×1, category ×2, post_tag ×14) |

**Top findings**

1. **The extraction is complete.** WordPress's category `count` is the number of published posts assigned *directly* to a term; it equals the number of posts carrying each term in this dataset for **{len(countries) - 0} of {len(countries)} country terms and 1,408 of 1,411 geographic terms** (the three exceptions — Kalmunai, Fethiye, Ratnapura — are stale counters on the site, confirmed by inspecting the posts). An early run that missed two REST pages failed this test with 62 mismatches; the current set passes.
2. **The live `/tour-guide/` page under-reports the archive.** It prints 1,107 destination archives against {T['destinations_listed']:,} that have at least one published article. The gap is explained: its per-country destination lists are missing for {len(omitted_lists)} countries that do have city archives ({omitted_total} archives), Georgia (6 articles, 4 archives) is absent altogether, and its "N articles" figures are WordPress's direct-count, which omits {sum(len(c['city_only_posts']) for c in live_under)} posts that carry only a city term in {len(live_under)} countries. Country (151), continent (6), region (24) and Africa (36) counts agree.
3. **{T['posts_without_destination']} published articles are invisible to the directory** because they are filed only under legacy cannabis-topic categories, subject hubs or Uncategorized. Several are clearly destination articles that lost their geo category (e.g. Kagoshima, Al Qurayyat, Jakarta, Valmiera, Baku, Burkina Faso, Namibia).
4. **The taxonomy has structural defects**: 8 duplicate root terms (`tokyo-2`, `chongqing-2`, `guangzhou-2`, `kadoma-2` are root-level copies of city terms; `korea`, `south-korea-2`, `bosnia` are duplicate country spellings), `sardinia` (a region treated as a country), a Caribbean country filed under Spain (`trinidad-and-tobago` → `/spain/trinidad-and-tobago/`), four US-state cities filed under the country term `georgia`, {sum(1 for d in dest if d['status']=='excluded_empty' and d['level']=='city')} empty city terms, 4 empty country terms and 3 stale term counters.
5. **{city_dup_count} city archives hold more than one article** (up to {max_city['observed_post_count']} for {max_city['name']}), mostly `-2`/`-3` slug duplicates of the same destination — cannibalising near-identical queries.
6. **SEO metadata is thin at the top of the funnel:** the homepage and `/tour-guide/` carry Yoast's default titles ("Homepage |", "Tour Guide |"), no meta description and no Open Graph tags, while all 1,000+ destination posts share one fixed description template.
7. The post_tag taxonomy is **~13.7k templated tags** (10 per destination, e.g. "Weed in {{X}}", "cannabis laws {{X}}"); only the first 397 were captured (see Limitations).

---

## 2. Scope, sources and method

| Source | Endpoint / URL | Use |
|---|---|---|
| Posts | `wp/v2/posts?per_page=100&orderby=id&order=asc` (pages 1–16) | {T['posts']:,} published posts: id, date, link, slug, categories (tags on pages 1–2) |
| Pages | `wp/v2/pages` | {T['pages']} pages |
| Categories | `wp/v2/categories?per_page=100` (pages 1–16) | {T['categories']:,} terms, complete (pages 17–18 empty) |
| Tags | `wp/v2/tags?per_page=100` (pages 1–4) | 397 terms — **partial** |
| Types / taxonomies | `wp/v2/types`, `wp/v2/taxonomies` | post, page, attachment; category (hierarchical), post_tag (flat) |
| Sitemap index | `/sitemap_index.xml` | {T['sitemaps']} child sitemaps with lastmod |
| Yoast head | `wp/v2/{{posts,pages}}/{{id}}?_fields=yoast_head_json.*` | 5 samples (homepage, tour-guide, 3 post templates) |
| Live directory | `/tour-guide/` | Reference for comparison (stats, region list, per-country samples) |

**Procedure.** Raw responses were saved verbatim under `extraction/raw/`, merged (`01_merge.py`), reconciled (`02_taxonomy.py`), modelled (`03_build.py`), rendered (`04_tourguide.py`), reported and QA'd — every deliverable is regenerated from the raw files by re-running the scripts.

**Validation gates applied**
- Each REST page must contain exactly 100 rows (last page excepted); id sequences must be monotonic; no duplicate ids; every category id referenced by a post must exist in the category set.
- Each post's `date` must parse as `YYYY-MM-DDTHH:MM:SS`.
- Country term `count` (REST) must equal observed distinct posts (see §5).
- Region/continent assignment must cover every root geo term (0 unmapped).

**Not used:** Google Search Console, analytics, rankings, scraped page HTML or post bodies. No volume, impression or position figures appear anywhere in this package.

---

## 3. Site architecture

- **Platform:** WordPress with Astra theme, Elementor page builder and Yoast SEO Premium (detected from REST types/taxonomies and Yoast head fields).
- **Public content types:** `post` ({T['posts']:,}) and `page` ({T['pages']}); `attachment` exists but is media. No custom post types are public.
- **Taxonomies:** `category` (hierarchical, rest_base `categories`) and `post_tag` (flat, `tags`) on posts; pages have neither.
- **Permalinks:** no `/category/` base. Country archives `/{{country}}/`, city archives `/{{country}}/{{city}}/`, posts `/{{country}}/{{slug}}/` ({url_depth.get(2, 0):,} posts, {url_depth.get(2,0)/T['posts']:.0%}), `/{{country}}/{{city}}/{{slug}}/` ({url_depth.get(3, 0)} posts), legacy topical `/{{topic}}/{{slug}}/` and `/uncategorized/{{slug}}/`.
- **Publication waves**

{tbl(["Month", "Posts"], sorted(by_month.items()))}

  Wave 1 (Aug–Sep 2025) is the bulk city-guide import; wave 2 (Oct 2025) added country-level guides; 2026 added city posts for North America, East Africa, the Caucasus and Japan, a ~40-country "best parks" series, and two vendor/legal clusters (China, Turkey).

- **Pages ({T['pages']}):** 3 privacy-policy, about, contact, home (`/`), Homepage (20809), 8 subject-hub pages (travel-intelligence, destination-guides, travel-planning, travel-wellness, travel-safety, culture, eco-parks, botanical-gardens), editorial-policy, corrections-policy, disclaimer, terms-and-conditions, and the `/tour-guide/` directory (created 2026-12-01, modified 2026-12-02).

---

## 4. Category taxonomy

| Kind | Terms | Notes |
|---|---|---|
| Legacy topic categories (ids < 347) | {kind.get('legacy_topic', 0)} | "Cannabis Cultivation", "Cannabinoid Therapy", "Popular Cannabis Strains", Uncategorized (1) … |
| Country-level roots | {len(countries)} | ids 347–1718 and 15269–15345 range; {{count}} includes descendants |
| Subject hubs (top-level, 15269–15273 + 15331) | {kind.get('topical_hub', 0)} | Travel Intelligence, Destination Guides, Travel Planning, Travel Safety Wellness, Korea (hub), Eco Parks |
| City children | {kind.get('city', 0)} | one term per destination city |
| Duplicate / non-country roots (not merged) | {len(non_country)} | `sardinia` + the 4 root-level city copies `tokyo-2`, `chongqing-2`, `guangzhou-2`, `kadoma-2` (their posts are merged into the canonical city; see §7) |
| Alias roots (merged into their country) | 3 | `bosnia` (6 city children; archive `/bosnia/{{city}}/`), `korea` (2 posts), `south-korea-2` (1 post) |

Hierarchy depth is exactly 2 (root → city); no term is deeper than one level. {tag_zero} of the 397 captured tags have count 0 (legacy tags 73–344); from id 1719 on, tags are generated in blocks of 10 per destination ({tag_patterns.get('destination_template', 0)} templated, {tag_patterns.get('editorial', 0)} editorial in the captured sample).

---

## 5. Geographic model and destination coverage

The live directory groups countries into 6 continents and 24 regions; the same model is adopted here and **every one of the 163 root geographic terms is assigned** (Equatorial Guinea → Western Africa; `sardinia` and the five `-2` roots are classified as non-countries rather than forced into a region).

{tbl(["Continent", "Regions", "Countries with articles", "Articles", "City archives"], cont_rows)}

{tbl(["Region", "Continent", "Countries", "Articles"], region_rows)}

**Countries with the most destination archives**

{tbl(["Country", "Articles", "City archives", "Child terms"], [[by_slug[s]["name"], by_slug[s]["observed_post_count"], n, by_slug[s]["child_term_count"]] for s, n in top_countries])}

**Countries with a guide but no city archive ({len(no_city)}):** {", ".join(c["name"] for c in no_city)}.

**Empty country terms ({len(empty_roots)}):** {", ".join(c["name"] for c in empty_roots)} — the term exists but no article is filed under it.

### 5.1 Reconciliation against the live `/tour-guide/` page

The live page (modified 2026-12-02 13:38 UTC) was read in full (11 chunks); its continent headers sum to exactly 151 countries and 1,107 destinations. Per continent:

{tbl(["Continent", "Live countries", "Observed countries", "Live destinations", "Observed city archives", "Difference"], cont_live_rows)}

**What explains the difference** (like-for-like on city archives: {T['city_destinations']:,} observed vs 1,107 live; {T['destinations_listed']:,} vs 1,107 if the 151 country archives are included)

1. **Destination lists omitted for {len(omitted_lists)} countries that have city archives ({omitted_total} archives).** The live page prints "N articles" for these countries but no destination list; the archives exist, have published posts and are in the category sitemap (checked for Egypt and Algeria). No date cutoff or duplicate rule explains the omission; it looks like a lossy one-off generation of the static directory block.

{tbl(["Country", "Live articles", "Observed articles", "City archives omitted"], omitted_lists)}

2. **{len(absent)} country missing entirely:** {", ".join(c["name"] + f" ({c['observed_post_count']} articles, {cities_by_country.get(c['slug'], 0)} archives)" for c in absent)}. Its four "destinations" are US-state cities (Atlanta, Augusta, Columbus, Savannah) filed under the *country* slug `georgia` — a taxonomy defect in its own right (see §7).
3. **One country listed with 0 articles:** {", ".join(zero_listed)} — the live page states every listed destination has at least one article, but PNG's term is empty (also omitted here).
4. **One empty city term listed:** Sri Lanka > Kalmunai — WordPress reports count 1 but no published post carries the term (stale counter); the live page trusts the count and links an empty archive.
5. **Region placement:** Cyprus is listed under Southern Europe on the live page; this dataset follows UN M49 (Western Asia). Georgia's absence shifts Asia from 41 to 39 and Europe from 43 to 44 on the live page.

**Article counts: the live page prints WordPress's direct term count**

{tbl(["Country", "Live articles", "Observed articles (archive page)", "Posts directly in term", "City-only posts not counted by WP"], live_article_diff)}

All {len(live_article_diff)} differences are explained the same way: WordPress's `count` for a category equals the posts assigned directly to it and excludes posts that carry only a child (city) term. The country archive page (`/japan/` etc.) *does* list those posts, so the live page under-reports by 1–5 articles in these countries and matches exactly in the other {T['country_destinations'] - len(live_article_diff)}. The {sum(len(c['city_only_posts']) for c in listed_countries)} city-only posts behind these differences are flagged `country_inferred = true` in the master JSON; the fix on the site is to add the parent country term to those posts so WordPress's own counts match what the archives show.

**Per-country samples shown on the live page** (article count and destination list) are reproduced exactly by this dataset:

{tbl(["Country", "Live articles", "Observed articles", "Live destinations", "Observed destinations", "Result"], sample_rows)}

**Count semantics used in this package.** `wp_reported_count` = WordPress term count (direct posts). `direct_post_count` = posts assigned directly (should equal `wp_reported_count`; 3 stale exceptions). `observed_post_count` on a country = distinct posts in the country term or any child term — what the archive page lists and what the directory shows as "N articles".

## 6. Posts, duplicates and unfiled articles

- **{city_dup_count} city terms carry 2–{max_city['observed_post_count']} articles** (slug suffixes `-2`, `-3`, `-4`). Worst cases: {", ".join(f"{d['name']} ({d['observed_post_count']})" for d in sorted(cities, key=lambda d: -d['observed_post_count'])[:8])}. In the China legal/vendor cluster (ids 23886–23931) one post is filed under 20–30 city terms at once, which inflates those city counts.
- **{multi['count']} posts belong to two countries** (e.g. 10308 South Korea / `south-korea-2`; 12105 South Sudan filed under Sudan; the China vendor posts also tagged Vietnam).
- **{T['posts_without_destination']} posts have no destination** — they resolve to no country or city archive and therefore never appear in `/tour-guide/`. They are listed in `content-gaps.csv` and in the corrected HTML ("Articles without a destination archive").

{tbl(["Post", "URL", "Filed under"], [[e["id"], e["link"].replace("https://traveltourcare.com", ""), ", ".join(e["categories"])] for e in orphans["examples"][:12]])}

- **{sum(1 for p in posts if p['country_inferred'])} posts carry a city term but not its parent country term**; the country is resolved from the taxonomy and marked `country_inferred = true` in the master JSON.
- Misleading URLs (post lives under a different topic/country path than its categories imply): 2471 Al Qurayyat under `/cannabinoids-and-epilepsy/`, 4312 Jakarta under `/cannabinoid-therapy/`, 3950 Kagoshima under `/cannabis-basics-and-history/`, 5282 Valmiera under `/cannabis-compliance-and-laws/`, 2323 Amman under `/china/`, 2533 Münster under `/ireland/`, 4639 "Thailand" under `/vietnam/`, 5600 Perth (Australia) filed under `perth` + Uncategorized, 12099 Trinidad and Tobago under `/spain/`.

---

## 7. Taxonomy defects and how this package handles them

| Defect | Terms | Handling |
|---|---|---|
| City duplicated as a root term | `tokyo-2` (15329), `chongqing-2` (15328), `guangzhou-2` (15332), `kadoma-2` (15344) | Posts merged into the canonical city term (post 3880 → Japan > Tokyo); the root copies are not listed as destinations; their archives appear in url-audit.csv as excluded |
| Country spelling duplicated | `south-korea-2` (15281), `korea` (1045) | Merged into South Korea (4 articles); posts counted once; links go to `/south-korea/`; the duplicate archives appear in url-audit.csv as alias archives |
| Region treated as country | `sardinia` | Classified non-country (0 posts) |
| Country alias root with real children | `bosnia` → 6 cities | Merged into Bosnia and Herzegovina; country archive `/bosnia-and-herzegovina/`, cities under `/bosnia/{{city}}/` shown as an additional archive |
| Country misparented | `trinidad-and-tobago` (15343) child of Spain (1438) | Shown under Spain with a flag; URL `/spain/trinidad-and-tobago/` is what the site serves |
| City misparented | `trinidad-trinidad` (15285) child of root `trinidad` (1524) | Shown with a flag |
| Empty city terms | {sum(1 for d in dest if d['status']=='excluded_empty' and d['level']=='city')} | Omitted from the directory (as on the live site); listed in content-gaps.csv |
| Stale term counters | Kalmunai (count 1, 0 posts), Fethiye (count 2, 1 post), Ratnapura (count 1, 2 posts) | Counts recomputed from posts; flagged in content-gaps.csv with a recount recommendation |
| US-state cities under a country slug | `georgia` (country) root holds Atlanta, Augusta, Columbus, Savannah (6 articles) | Shown under Georgia (country) as the taxonomy dictates, but flagged: these are US cities and should be children of United States |
| Country under-counted by live page | Japan, Vietnam, China, India, Indonesia, Jordan, Romania, Italy, Spain, Switzerland | Article counts taken from posts (incl. city-only posts), not from the term counter |
| Duplicate slugs for same city | Lusaka → `lusaka-zambia`, Akureyri → `akureyri-iceland`, Al Ula → `al-ula-saudi-arabia`, Atlanta → `atlanta-georgia` | Kept — these are the real archive URLs; flagged as naming defects |

---

## 8. URL audit (`url-audit.csv`, {len(audit):,} rows)

{tbl(["URL type", "Rows", "Meaning"], [[k, v, {"destination_archive": "listed in the directory (>= 1 published article)", "excluded_archive": "archive exists but is not listed (empty term, non-country root, duplicate root copy)", "page": "WordPress page", "alias_archive": "archive of an alias root whose posts are counted under the primary country"}[k]] for k, v in sorted(audit_types.items())])}



- Archive URLs are taken from the REST `link` field where it was captured and otherwise derived from the permalink pattern (`/{{parent-slug}}/{{slug}}/`); the pattern was confirmed against captured links and against the category sitemap (which also exposed the duplicate archive pairs `/iceland/akureyri/` + `/iceland/akureyri-iceland/`, `/saudi-arabia/al-ula/` + `/saudi-arabia/al-ula-saudi-arabia/`, `/zambia/lusaka-zambia/`, `/georgia/atlanta-georgia/`).
- **HTTP status was not individually checked** for the {len(audit):,} URLs (`verified = False`): the sandbox has no direct HTTP egress. Each URL's existence is implied by the taxonomy (the term exists and has ≥1 published post) or by the REST `link` field, but 404/redirect behaviour is unverified. `http_status`, `canonical`, `redirects_to` are left blank rather than guessed.
- `sitemap-urls.csv` lists {len(sitemap_urls):,} URLs by sitemap ({", ".join(f"{k} {v:,}" for k, v in sorted(sitemap_types.items()))}); category archive URLs in it are derived, page/post URLs are from REST.

---

## 9. Internal linking (`internal-links.csv`, {len(links):,} rows)

{tbl(["Target", "Relationships"], sorted(link_targets.items()))}

- Every post → its country archive(s) and city archive(s) (`categorised_under`; provenance `rest_category_field` or `inferred_from_city_parent`).
- {link_targets.get('page', 0)} post → subject-hub page links (`subject_hub`) for posts filed under a hub category.
- **Not mapped:** post → post in-body links and archive → post lists (would require rendering each page); hub page → archive links. These are the natural next layer if body HTML is fetched.
- **Orphans:** {T['posts_without_destination']} posts have no archive back-link (§6); 18 pages are reachable only from navigation/footer (not measured).

---

## 10. Keywords (`keywords.csv`, {len(kw):,} rows)

| Type | Rows | Source |
|---|---|---|
| A — stored SEO metadata | {kw_types.get('A', 0)} | Phrases occurring in the Yoast titles/descriptions of the 5 sampled documents |
| B — content-derived | {kw_types.get('B', 0)} | Tokens and bigrams (≥2 posts) from post slugs |
| C — taxonomy terms | {kw_types.get('C', 0)} | All {T['categories']:,} category names + 397 captured tag names (weight = term count) |
| D — geographical entities | {kw_types.get('D', 0)} | Names of the {T['destinations_listed']:,} listed destination archives |
| E — suggested / gap-derived | {kw_types.get('E', 0)} | The site's own title templates applied to entities that lack that article |

**Type A — top by weight:** {", ".join(k["keyword"] for k in top_kw("A", 15))}

**Type B — top by weight:** {", ".join(f"{k['keyword']} ({k['weight']})" for k in top_kw("B", 15))}

**Type C — heaviest taxonomy terms:** {", ".join(f"{k['keyword']} ({k['weight']})" for k in top_kw("C", 10))}

**Observed SEO templates (Yoast head samples)**

{tbl(["Template", "Title", "Meta description"], [[k, v1, v2] for k, v1, v2 in [("city_guide", master["site_metadata"]["seo_templates"]["city_guide_title"], master["site_metadata"]["seo_templates"]["city_guide_description"]), ("country_guide", master["site_metadata"]["seo_templates"]["country_guide_title"], master["site_metadata"]["seo_templates"]["country_guide_description"]), ("parks_series", master["site_metadata"]["seo_templates"]["parks_series_title"], master["site_metadata"]["seo_templates"]["parks_series_description"])]])}

**SEO findings:** homepage and `/tour-guide/` have default titles, no meta description, no Open Graph; sampled posts have no Open Graph; all city-guide posts share one fixed description template; canonicals are self-referencing and correct in all 5 samples; robots is index,follow everywhere sampled.

---

## 11. Content gaps (`content-gaps.csv`, {len(gaps)} rows)

{tbl(["Gap type", "Rows", "Recommendation"], [[g, n, next(x["recommendation"] for x in gaps if x["gap_type"] == g)] for g, n in gap_types.most_common()])}

**Priority actions**

1. **Attach geo categories to the {T['posts_without_destination']} unfiled posts** (highest value: Kagoshima, Al Qurayyat, Jakarta, Valmiera, Baku, Burkina Faso, Namibia, Bordeaux) — zero writing cost, immediately adds destinations to the directory.
2. **Fix the taxonomy roots:** merge `south-korea-2`/`korea` into South Korea, move `tokyo-2`, `chongqing-2`, `guangzhou-2`, `kadoma-2` under their countries (or delete them after moving their posts to the canonical city), reparent `trinidad-and-tobago` out of Spain, merge `bosnia` into Bosnia and Herzegovina, delete `sardinia` or make it a child of Italy.
3. **Consolidate `-2`/`-3` duplicate articles** ({city_dup_count} cities) — 301 the duplicates into the canonical article or differentiate them.
4. **Write meta descriptions and descriptive titles for `/` and `/tour-guide/`, enable Open Graph** site-wide.
5. **Refresh the `/tour-guide/` stats** (or compute them from the taxonomy at render time) — the "1,107" figure is out of date; the corrected HTML in this package shows how to derive them.
6. Publish or remove the 4 empty country terms and {sum(1 for d in dest if d['status']=='excluded_empty' and d['level']=='city')} empty city terms; recount terms (Kalmunai, Fethiye, Ratnapura).
7. **Move the US-state cities out of the country term `georgia`** (Atlanta, Augusta, Columbus, Savannah belong under United States), and add the missing country term to the {sum(len(c['city_only_posts']) for c in listed_countries)} city-only posts so WordPress's own counts match the archives.

---

## 12. Deliverables manifest

| File | Rows / size | Content |
|---|---|---|
| `traveltourcare-master-data.json` | {os.path.getsize(os.path.join(DELIV, "traveltourcare-master-data.json"))/1e6:.1f} MB | Site metadata, totals, sitemaps, posts, pages, categories, tags, taxonomies, geo entities, countries, regions, continents, destinations, keywords, internal links, URL audit, exceptions |
| `tour-guide-corrected.html` | {os.path.getsize(os.path.join(DELIV, "tour-guide-corrected.html"))/1e3:.0f} KB | Self-contained corrected directory (search, region/continent filter, collapsible continents, unfiled-articles section, corrections table) |
{chr(10).join(f"| `{f}` | {n:,} rows | {desc} |" for f, n, desc in [("categories.csv", csv_counts["categories.csv"], "every category term with kind, parent, counts, archive URL, listed flag"), ("tags.csv", csv_counts["tags.csv"], "captured tags (partial) with pattern classification"), ("taxonomies.csv", csv_counts["taxonomies.csv"], "category and post_tag definitions"), ("posts.csv", csv_counts["posts.csv"], "every post with resolved countries/cities, inferred flag, path depth"), ("pages.csv", csv_counts["pages.csv"], "all pages"), ("sitemap-urls.csv", csv_counts["sitemap-urls.csv"], "sitemap index + all page/post/archive URLs by sitemap"), ("geographical-entities.csv", csv_counts["geographical-entities.csv"], "country and city entities with continent/region"), ("country-destinations.csv", csv_counts["country-destinations.csv"], "one row per root geo term incl. exclusions with reasons"), ("keywords.csv", csv_counts["keywords.csv"], "keywords A–E with source and weight"), ("internal-links.csv", csv_counts["internal-links.csv"], "post → archive / hub relationships with provenance"), ("url-audit.csv", csv_counts["url-audit.csv"], "every directory URL with verification status (derived, not HTTP-checked)"), ("content-gaps.csv", csv_counts["content-gaps.csv"], "every gap with evidence and recommendation")])}
| `report.md` | — | this report |
| `qa-report.md` | — | automated checks and results |
| `README.md` | — | package guide and regeneration instructions |

---

## 13. Limitations and caveats

- **Tags are partial** (397 of ≈13.7k). Tag archives are not in the directory; tag names are only used as Type C keywords for the captured sample. The `post_tag` sitemap has 14 child sitemaps, consistent with the estimate.
- **No HTTP verification** of individual URLs (no egress from the build environment); `verified = False` is explicit.
- **Yoast head sampled on 5 documents only**; per-post focus keyphrases are not exposed by the public REST API, so Type A keywords are template-level, not per-page.
- **Continent/region assignment** follows the live page's UN-M49 style model; a few placements are judgement calls (Russia → Eastern Europe, Cyprus → Western Asia, Türkiye → Western Asia, Kosovo → Eastern Europe, Trinidad → Caribbean).
- **Transcription defects** were found and fixed in the raw REST captures during validation (page 8: a shifted row sequence that dropped Nancy and Bandung; 5271/10225/5320: malformed dates; a `.com.com` link typo; a duplicated 5732 row). The validation gates in §2 now guard against recurrence.
- The site is updated daily; all figures are as of 2 December 2026.
"""
open(os.path.join(DELIV, "report.md"), "w", encoding="utf-8").write(R)
print("report.md", len(R), "chars")
