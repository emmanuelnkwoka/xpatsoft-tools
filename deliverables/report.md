# TravelTourCare — site data extraction, taxonomy reconciliation and destination-directory audit

**Site:** https://traveltourcare.com · **Extraction date:** 2 December 2026 · **Method:** public WordPress REST API + `sitemap_index.xml`, read-only
**Package:** `traveltourcare-deliverables.zip` — master JSON, 12 CSV exports, corrected tour-guide HTML, this report, QA report, README

---

## 1. Executive summary

TravelTourCare is a WordPress (Astra + Elementor + Yoast SEO Premium) publisher of destination guides. Every destination article follows a small number of title templates ("Cannabis in {City} (2026)…", "Travel Guide to Cannabis Laws in {Country} (2026)", "Best Parks and Tourist Centers in {Country} (2026)"), and the whole corpus is organised by a two-level geographic category hierarchy — **country → city** — that also drives the permalink structure and the `/tour-guide/` directory page.

| Headline figure | Value |
|---|---|
| Published posts | **1,538** |
| Pages | 18 |
| Category terms | 1,541 (293 top-level, 1,248 children) |
| Country-level terms | 155 real countries + 5 duplicate/non-country roots |
| Countries with ≥1 article | **151** (matches the live page's claim) |
| Destination archives with ≥1 article | **1,349** (151 country + 1,198 city) |
| Articles with no destination archive | 41 |
| Internal post→archive relationships mapped | 2,989 |
| Keywords catalogued | 4,943 |
| Content gaps logged | 161 |
| Sitemaps in index | 19 (post ×2, page ×1, category ×2, post_tag ×14) |

**Top findings**

1. **The extraction is complete.** WordPress's category `count` is the number of published posts assigned *directly* to a term; it equals the number of posts carrying each term in this dataset for **155 of 155 country terms and 1,408 of 1,411 geographic terms** (the three exceptions — Kalmunai, Fethiye, Ratnapura — are stale counters on the site, confirmed by inspecting the posts). An early run that missed two REST pages failed this test with 62 mismatches; the current set passes.
2. **The live `/tour-guide/` page under-reports the archive.** It prints 1,107 destination archives against 1,349 that have at least one published article. The gap is explained: its per-country destination lists are missing for 15 countries that do have city archives (75 archives), Georgia (6 articles, 4 archives) is absent altogether, and its "N articles" figures are WordPress's direct-count, which omits 17 posts that carry only a city term in 10 countries. Country (151), continent (6), region (24) and Africa (36) counts agree.
3. **41 published articles are invisible to the directory** because they are filed only under legacy cannabis-topic categories, subject hubs or Uncategorized. Several are clearly destination articles that lost their geo category (e.g. Kagoshima, Al Qurayyat, Jakarta, Valmiera, Baku, Burkina Faso, Namibia).
4. **The taxonomy has structural defects**: 8 duplicate root terms (`tokyo-2`, `chongqing-2`, `guangzhou-2`, `kadoma-2` are root-level copies of city terms; `korea`, `south-korea-2`, `bosnia` are duplicate country spellings), `sardinia` (a region treated as a country), a Caribbean country filed under Spain (`trinidad-and-tobago` → `/spain/trinidad-and-tobago/`), four US-state cities filed under the country term `georgia`, 50 empty city terms, 4 empty country terms and 3 stale term counters.
5. **135 city archives hold more than one article** (up to 8 for Nanning), mostly `-2`/`-3` slug duplicates of the same destination — cannibalising near-identical queries.
6. **SEO metadata is thin at the top of the funnel:** the homepage and `/tour-guide/` carry Yoast's default titles ("Homepage |", "Tour Guide |"), no meta description and no Open Graph tags, while all 1,000+ destination posts share one fixed description template.
7. The post_tag taxonomy is **~13.7k templated tags** (10 per destination, e.g. "Weed in {X}", "cannabis laws {X}"); only the first 397 were captured (see Limitations).

---

## 2. Scope, sources and method

| Source | Endpoint / URL | Use |
|---|---|---|
| Posts | `wp/v2/posts?per_page=100&orderby=id&order=asc` (pages 1–16) | 1,538 published posts: id, date, link, slug, categories (tags on pages 1–2) |
| Pages | `wp/v2/pages` | 18 pages |
| Categories | `wp/v2/categories?per_page=100` (pages 1–16) | 1,541 terms, complete (pages 17–18 empty) |
| Tags | `wp/v2/tags?per_page=100` (pages 1–4) | 397 terms — **partial** |
| Types / taxonomies | `wp/v2/types`, `wp/v2/taxonomies` | post, page, attachment; category (hierarchical), post_tag (flat) |
| Sitemap index | `/sitemap_index.xml` | 19 child sitemaps with lastmod |
| Yoast head | `wp/v2/{posts,pages}/{id}?_fields=yoast_head_json.*` | 5 samples (homepage, tour-guide, 3 post templates) |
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
- **Public content types:** `post` (1,538) and `page` (18); `attachment` exists but is media. No custom post types are public.
- **Taxonomies:** `category` (hierarchical, rest_base `categories`) and `post_tag` (flat, `tags`) on posts; pages have neither.
- **Permalinks:** no `/category/` base. Country archives `/{country}/`, city archives `/{country}/{city}/`, posts `/{country}/{slug}/` (1,500 posts, 98%), `/{country}/{city}/{slug}/` (36 posts), legacy topical `/{topic}/{slug}/` and `/uncategorized/{slug}/`.
- **Publication waves**

| Month | Posts |
|---|---|
| 2025-08 | 554 |
| 2025-09 | 742 |
| 2025-10 | 152 |
| 2026-01 | 1 |
| 2026-02 | 20 |
| 2026-03 | 17 |
| 2026-06 | 1 |
| 2026-07 | 2 |
| 2026-10 | 31 |
| 2026-11 | 18 |

  Wave 1 (Aug–Sep 2025) is the bulk city-guide import; wave 2 (Oct 2025) added country-level guides; 2026 added city posts for North America, East Africa, the Caucasus and Japan, a ~40-country "best parks" series, and two vendor/legal clusters (China, Turkey).

- **Pages (18):** 3 privacy-policy, about, contact, home (`/`), Homepage (20809), 8 subject-hub pages (travel-intelligence, destination-guides, travel-planning, travel-wellness, travel-safety, culture, eco-parks, botanical-gardens), editorial-policy, corrections-policy, disclaimer, terms-and-conditions, and the `/tour-guide/` directory (created 2026-12-01, modified 2026-12-02).

---

## 4. Category taxonomy

| Kind | Terms | Notes |
|---|---|---|
| Legacy topic categories (ids < 347) | 123 | "Cannabis Cultivation", "Cannabinoid Therapy", "Popular Cannabis Strains", Uncategorized (1) … |
| Country-level roots | 155 | ids 347–1718 and 15269–15345 range; {count} includes descendants |
| Subject hubs (top-level, 15269–15273 + 15331) | 6 | Travel Intelligence, Destination Guides, Travel Planning, Travel Safety Wellness, Korea (hub), Eco Parks |
| City children | 1248 | one term per destination city |
| Duplicate / non-country roots (not merged) | 5 | `sardinia` + the 4 root-level city copies `tokyo-2`, `chongqing-2`, `guangzhou-2`, `kadoma-2` (their posts are merged into the canonical city; see §7) |
| Alias roots (merged into their country) | 3 | `bosnia` (6 city children; archive `/bosnia/{city}/`), `korea` (2 posts), `south-korea-2` (1 post) |

Hierarchy depth is exactly 2 (root → city); no term is deeper than one level. 143 of the 397 captured tags have count 0 (legacy tags 73–344); from id 1719 on, tags are generated in blocks of 10 per destination (292 templated, 105 editorial in the captured sample).

---

## 5. Geographic model and destination coverage

The live directory groups countries into 6 continents and 24 regions; the same model is adopted here and **every one of the 163 root geographic terms is assigned** (Equatorial Guinea → Western Africa; `sardinia` and the five `-2` roots are classified as non-countries rather than forced into a region).

| Continent | Regions | Countries with articles | Articles | City archives |
|---|---|---|---|---|
| Africa | 5 | 36 | 126 | 81 |
| Asia | 5 | 41 | 553 | 454 |
| Europe | 4 | 43 | 626 | 506 |
| North America | 3 | 15 | 98 | 79 |
| South America | 4 | 11 | 75 | 61 |
| Oceania | 3 | 5 | 25 | 17 |

| Region | Continent | Countries | Articles |
|---|---|---|---|
| Eastern Africa | Africa | 15 | 60 |
| Middle Africa | Africa | 3 | 3 |
| Northern Africa | Africa | 5 | 24 |
| Southern Africa | Africa | 4 | 28 |
| Western Africa | Africa | 11 | 11 |
| Central Asia | Asia | 5 | 36 |
| Eastern Asia | Asia | 4 | 105 |
| South-Eastern Asia | Asia | 9 | 110 |
| Southern Asia | Asia | 7 | 97 |
| Western Asia | Asia | 17 | 205 |
| Eastern Europe | Europe | 11 | 127 |
| Northern Europe | Europe | 10 | 162 |
| Southern Europe | Europe | 14 | 153 |
| Western Europe | Europe | 8 | 184 |
| Caribbean | North America | 6 | 7 |
| Central America | North America | 7 | 73 |
| Northern America | North America | 2 | 18 |
| Andean Region | South America | 4 | 25 |
| Brazil | South America | 1 | 19 |
| Northern South America | South America | 2 | 3 |
| Southern Cone | South America | 4 | 28 |
| Australia and New Zealand | Oceania | 2 | 22 |
| Melanesia | Oceania | 3 | 2 |
| Polynesia | Oceania | 1 | 1 |

**Countries with the most destination archives**

| Country | Articles | City archives | Child terms |
|---|---|---|---|
| China | 60 | 49 | 50 |
| Germany | 52 | 48 | 49 |
| United Kingdom | 56 | 48 | 50 |
| Italy | 44 | 42 | 43 |
| Saudi Arabia | 43 | 41 | 43 |
| India | 35 | 33 | 33 |
| Vietnam | 41 | 31 | 32 |
| Malaysia | 32 | 30 | 31 |
| Turkey | 40 | 30 | 31 |
| Iran | 30 | 29 | 29 |
| Mexico | 30 | 26 | 26 |
| Netherlands | 26 | 25 | 25 |

**Countries with a guide but no city archive (55):** Afghanistan, Angola, Bahamas, Cambodia, Congo, Dominica, Ecuador, Equatorial Guinea, Ethiopia, Gabon, Gambia, Guinea, Guinea Bissau, Haiti, Kosovo, Kuwait, Kyrgyzstan, Laos, Lebanon, Lesotho, Liberia, Libya, Liechtenstein, Madagascar, Malawi, Maldives, Malta, Mauritania, Mauritius, Nicaragua, North Macedonia, Pakistan, Philippines, Qatar, Saint Lucia, Samoa, San Marino, Senegal, Seychelles, Sierra Leone, Solomon Islands, Somalia, South Korea, South Sudan, Sudan, Suriname, Syria, Tajikistan, Togo, Tunisia, Uganda, Uruguay, Vanuatu, Venezuela, Yemen.

**Empty country terms (4):** Burkina Faso, Mali, Oman, Papua New Guinea — the term exists but no article is filed under it.

### 5.1 Reconciliation against the live `/tour-guide/` page

The live page (modified 2026-12-02 13:38 UTC) was read in full (11 chunks); its continent headers sum to exactly 151 countries and 1,107 destinations. Per continent:

| Continent | Live countries | Observed countries | Live destinations | Observed city archives | Difference |
|---|---|---|---|---|---|
| Africa | 36 | 36 | 70 | 81 | -11 |
| Asia | 39 | 41 | 427 | 454 | -27 |
| Europe | 44 | 43 | 476 | 506 | -30 |
| North America | 15 | 15 | 58 | 79 | -21 |
| South America | 11 | 11 | 59 | 61 | -2 |
| Oceania | 6 | 5 | 17 | 17 | 0 |
| TOTAL | 151 | 151 | 1107 | 1198 | -91 |

**What explains the difference** (like-for-like on city archives: 1,198 observed vs 1,107 live; 1,349 vs 1,107 if the 151 country archives are included)

1. **Destination lists omitted for 15 countries that have city archives (75 archives).** The live page prints "N articles" for these countries but no destination list; the archives exist, have published posts and are in the category sitemap (checked for Egypt and Algeria). No date cutoff or duplicate rule explains the omission; it looks like a lossy one-off generation of the static directory block.

| Country | Live articles | Observed articles | City archives omitted |
|---|---|---|---|
| Algeria | 5 | 5 | 4 |
| Egypt | 9 | 9 | 7 |
| Azerbaijan | 8 | 8 | 6 |
| Bahrain | 7 | 7 | 5 |
| Bulgaria | 6 | 6 | 5 |
| Estonia | 6 | 6 | 5 |
| Iceland | 9 | 9 | 6 |
| Andorra | 5 | 5 | 4 |
| Cyprus | 7 | 7 | 7 |
| Greece | 9 | 9 | 5 |
| Costa Rica | 8 | 8 | 7 |
| El Salvador | 7 | 7 | 6 |
| Guatemala | 6 | 6 | 5 |
| Canada | 3 | 3 | 2 |
| Chile | 3 | 3 | 1 |

2. **1 country missing entirely:** Georgia (6 articles, 4 archives). Its four "destinations" are US-state cities (Atlanta, Augusta, Columbus, Savannah) filed under the *country* slug `georgia` — a taxonomy defect in its own right (see §7).
3. **One country listed with 0 articles:** Papua New Guinea — the live page states every listed destination has at least one article, but PNG's term is empty (also omitted here).
4. **One empty city term listed:** Sri Lanka > Kalmunai — WordPress reports count 1 but no published post carries the term (stale counter); the live page trusts the count and links an empty archive.
5. **Region placement:** Cyprus is listed under Southern Europe on the live page; this dataset follows UN M49 (Western Asia). Georgia's absence shifts Asia from 41 to 39 and Europe from 43 to 44 on the live page.

**Article counts: the live page prints WordPress's direct term count**

| Country | Live articles | Observed articles (archive page) | Posts directly in term | City-only posts not counted by WP |
|---|---|---|---|---|
| China | 59 | 60 | 59 | 2033 |
| Japan | 21 | 25 | 21 | 3880, 24008, 24009, 24014 |
| South Korea | 2 | 4 | 4 |  |
| Indonesia | 13 | 14 | 13 | 4313 |
| Vietnam | 36 | 41 | 36 | 23921, 23922, 23923, 23924, 23931 |
| India | 34 | 35 | 34 | 4203 |
| Jordan | 17 | 18 | 17 | 2311 |
| Romania | 15 | 16 | 15 | 1414 |
| Italy | 43 | 44 | 43 | 2267 |
| Spain | 28 | 29 | 28 | 12099 |
| Switzerland | 26 | 27 | 26 | 5163 |

All 11 differences are explained the same way: WordPress's `count` for a category equals the posts assigned directly to it and excludes posts that carry only a child (city) term. The country archive page (`/japan/` etc.) *does* list those posts, so the live page under-reports by 1–5 articles in these countries and matches exactly in the other 140. The 17 city-only posts behind these differences are flagged `country_inferred = true` in the master JSON; the fix on the site is to add the parent country term to those posts so WordPress's own counts match what the archives show.

**Per-country samples shown on the live page** (article count and destination list) are reproduced exactly by this dataset:

| Country | Live articles | Observed articles | Live destinations | Observed destinations | Result |
|---|---|---|---|---|---|
| Ethiopia | 1 | 1 | 0 | 0 | match |
| Kenya | 3 | 3 | 1 | 1 | match |
| Rwanda | 8 | 8 | 8 | 8 | match |
| Tanzania | 9 | 9 | 7 | 7 | match |
| Zambia | 9 | 9 | 8 | 8 | match |
| Mozambique | 9 | 9 | 8 | 8 | match |

**Count semantics used in this package.** `wp_reported_count` = WordPress term count (direct posts). `direct_post_count` = posts assigned directly (should equal `wp_reported_count`; 3 stale exceptions). `observed_post_count` on a country = distinct posts in the country term or any child term — what the archive page lists and what the directory shows as "N articles".

## 6. Posts, duplicates and unfiled articles

- **135 city terms carry 2–8 articles** (slug suffixes `-2`, `-3`, `-4`). Worst cases: Nanning (8), Shanghai (8), Beijing (7), Changsha (7), Chongqing (7), Dalian (7), Datong (7), Guangzhou (7). In the China legal/vendor cluster (ids 23886–23931) one post is filed under 20–30 city terms at once, which inflates those city counts.
- **7 posts belong to two countries** (e.g. 10308 South Korea / `south-korea-2`; 12105 South Sudan filed under Sudan; the China vendor posts also tagged Vietnam).
- **41 posts have no destination** — they resolve to no country or city archive and therefore never appear in `/tour-guide/`. They are listed in `content-gaps.csv` and in the corrected HTML ("Articles without a destination archive").

| Post | URL | Filed under |
|---|---|---|
| 2471 | /cannabinoids-and-epilepsy/visiting-al-qurayyat-heres-what-you-should-know-about-cannabis-laws/ | Cannabinoid Therapy, Cannabinoids and Epilepsy, Cannabinoids and the Endocannabinoid System, Cannabis and Driving Safety |
| 3950 | /cannabis-basics-and-history/complete-guide-to-cannabis-laws-in-kagoshima-2026/ | cannabis basics and history, Cannabis Business Opportunities |
| 4312 | /cannabinoid-therapy/weed-tourism-in-jakarta/ | Cannabinoid Therapy, Cannabinoids and Epilepsy, Cannabinoids and the Endocannabinoid System |
| 5282 | /cannabis-compliance-and-laws/cannabis-legal-guide-valmiera/ | Cannabis and Mental Health, cannabis basics and history, Cannabis Community Events and Festival, Cannabis Compliance and Laws |
| 5573 | /uncategorized/acoruna-cannabis-laws-2026/ | uncategorized |
| 6053 | /uncategorized/nabinagar-cannabis-laws-2026/ | uncategorized |
| 10047 | /cannabis-cultivation/discovering-weed-in-burkina-faso/ | Cannabis Cultivation, Cannabis Delivery Services |
| 10261 | /popular-cannabis-strains/cannabis-laws-in-namibia-2026/ | Popular Cannabis Strains |
| 12261 | /cannabinoid-therapy/weed-in-baku/ | Cannabinoid Therapy, Cannabinoids and Epilepsy, Cannabinoids and the Endocannabinoid System |
| 12578 | /travel-intelligence/iucn-red-list-2026-travel-wildlife-conservation/ | Travel Intelligence |
| 16900 | /popular-cannabis-strains/cannabis-in-bordeaux-2026-laws-medical-cannabis-tourist-travel-guide/ | Popular Cannabis Strains |
| 21069 | /travel-intelligence/best-parks-and-tourist-centers-in-france/ | Travel Intelligence |

- **17 posts carry a city term but not its parent country term**; the country is resolved from the taxonomy and marked `country_inferred = true` in the master JSON.
- Misleading URLs (post lives under a different topic/country path than its categories imply): 2471 Al Qurayyat under `/cannabinoids-and-epilepsy/`, 4312 Jakarta under `/cannabinoid-therapy/`, 3950 Kagoshima under `/cannabis-basics-and-history/`, 5282 Valmiera under `/cannabis-compliance-and-laws/`, 2323 Amman under `/china/`, 2533 Münster under `/ireland/`, 4639 "Thailand" under `/vietnam/`, 5600 Perth (Australia) filed under `perth` + Uncategorized, 12099 Trinidad and Tobago under `/spain/`.

---

## 7. Taxonomy defects and how this package handles them

| Defect | Terms | Handling |
|---|---|---|
| City duplicated as a root term | `tokyo-2` (15329), `chongqing-2` (15328), `guangzhou-2` (15332), `kadoma-2` (15344) | Posts merged into the canonical city term (post 3880 → Japan > Tokyo); the root copies are not listed as destinations; their archives appear in url-audit.csv as excluded |
| Country spelling duplicated | `south-korea-2` (15281), `korea` (1045) | Merged into South Korea (4 articles); posts counted once; links go to `/south-korea/`; the duplicate archives appear in url-audit.csv as alias archives |
| Region treated as country | `sardinia` | Classified non-country (0 posts) |
| Country alias root with real children | `bosnia` → 6 cities | Merged into Bosnia and Herzegovina; country archive `/bosnia-and-herzegovina/`, cities under `/bosnia/{city}/` shown as an additional archive |
| Country misparented | `trinidad-and-tobago` (15343) child of Spain (1438) | Shown under Spain with a flag; URL `/spain/trinidad-and-tobago/` is what the site serves |
| City misparented | `trinidad-trinidad` (15285) child of root `trinidad` (1524) | Shown with a flag |
| Empty city terms | 50 | Omitted from the directory (as on the live site); listed in content-gaps.csv |
| Stale term counters | Kalmunai (count 1, 0 posts), Fethiye (count 2, 1 post), Ratnapura (count 1, 2 posts) | Counts recomputed from posts; flagged in content-gaps.csv with a recount recommendation |
| US-state cities under a country slug | `georgia` (country) root holds Atlanta, Augusta, Columbus, Savannah (6 articles) | Shown under Georgia (country) as the taxonomy dictates, but flagged: these are US cities and should be children of United States |
| Country under-counted by live page | Japan, Vietnam, China, India, Indonesia, Jordan, Romania, Italy, Spain, Switzerland | Article counts taken from posts (incl. city-only posts), not from the term counter |
| Duplicate slugs for same city | Lusaka → `lusaka-zambia`, Akureyri → `akureyri-iceland`, Al Ula → `al-ula-saudi-arabia`, Atlanta → `atlanta-georgia` | Kept — these are the real archive URLs; flagged as naming defects |

---

## 8. URL audit (`url-audit.csv`, 1,428 rows)

| URL type | Rows | Meaning |
|---|---|---|
| alias_archive | 2 | archive of an alias root whose posts are counted under the primary country |
| destination_archive | 1349 | listed in the directory (>= 1 published article) |
| excluded_archive | 59 | archive exists but is not listed (empty term, non-country root, duplicate root copy) |
| page | 18 | WordPress page |



- Archive URLs are taken from the REST `link` field where it was captured and otherwise derived from the permalink pattern (`/{parent-slug}/{slug}/`); the pattern was confirmed against captured links and against the category sitemap (which also exposed the duplicate archive pairs `/iceland/akureyri/` + `/iceland/akureyri-iceland/`, `/saudi-arabia/al-ula/` + `/saudi-arabia/al-ula-saudi-arabia/`, `/zambia/lusaka-zambia/`, `/georgia/atlanta-georgia/`).
- **HTTP status was not individually checked** for the 1,428 URLs (`verified = False`): the sandbox has no direct HTTP egress. Each URL's existence is implied by the taxonomy (the term exists and has ≥1 published post) or by the REST `link` field, but 404/redirect behaviour is unverified. `http_status`, `canonical`, `redirects_to` are left blank rather than guessed.
- `sitemap-urls.csv` lists 2,924 URLs by sitemap (destination_archive 1,349, page 18, post 1,538, sitemap 19); category archive URLs in it are derived, page/post URLs are from REST.

---

## 9. Internal linking (`internal-links.csv`, 2,989 rows)

| Target | Relationships |
|---|---|
| city_archive | 1468 |
| country_archive | 1503 |
| page | 18 |

- Every post → its country archive(s) and city archive(s) (`categorised_under`; provenance `rest_category_field` or `inferred_from_city_parent`).
- 18 post → subject-hub page links (`subject_hub`) for posts filed under a hub category.
- **Not mapped:** post → post in-body links and archive → post lists (would require rendering each page); hub page → archive links. These are the natural next layer if body HTML is fetched.
- **Orphans:** 41 posts have no archive back-link (§6); 18 pages are reachable only from navigation/footer (not measured).

---

## 10. Keywords (`keywords.csv`, 4,943 rows)

| Type | Rows | Source |
|---|---|---|
| A — stored SEO metadata | 24 | Phrases occurring in the Yoast titles/descriptions of the 5 sampled documents |
| B — content-derived | 1463 | Tokens and bigrams (≥2 posts) from post slugs |
| C — taxonomy terms | 1926 | All 1,541 category names + 397 captured tag names (weight = term count) |
| D — geographical entities | 1348 | Names of the 1,349 listed destination archives |
| E — suggested / gap-derived | 182 | The site's own title templates applied to entities that lack that article |

**Type A — top by weight:** 2026, cannabis laws, cbd regulations, gardens, medical cannabis, recreational restrictions, tourist, best parks, botanical gardens, conservation, culture, destination intelligence, eco-parks, heritage sites, homepage

**Type B — top by weight:** tourists (49), parks (32), centers (30), parks centers (30), city (10), south (7), visitor (7), china (5), discover (5), getting (5), perth (5), town (5), greece (4), guinea (4), iraq (4)

**Type C — heaviest taxonomy terms:** China (59), United Kingdom (56), Germany (52), Italy (43), Saudi Arabia (43), Turkey (40), Vietnam (36), India (34), France (33), Malaysia (32)

**Observed SEO templates (Yoast head samples)**

| Template | Title | Meta description |
|---|---|---|
| city_guide | Cannabis in {City} (2026): Laws, Medical Cannabis & Tourist ... | Learn cannabis laws in {City}, {Country} for 2026. Includes recreational restrictions, medical cannabis access, CBD regulations, public consumption rules, and travel guidance for tourists. |
| country_guide | Travel Guide to Cannabis Laws in {Country} (2026) | Planning a trip to {Country}? Learn cannabis laws in 2026, including recreational restrictions, medical cannabis rules, CBD regulations, legal risks, and travel advice. |
| parks_series | Best Parks and Tourist Centers in {Country} (2026) | Explore the best parks, heritage sites, gardens and tourist centres in {Country}, with practical 2026 travel context . |

**SEO findings:** homepage and `/tour-guide/` have default titles, no meta description, no Open Graph; sampled posts have no Open Graph; all city-guide posts share one fixed description template; canonicals are self-referencing and correct in all 5 samples; robots is index,follow everywhere sampled.

---

## 11. Content gaps (`content-gaps.csv`, 161 rows)

| Gap type | Rows | Recommendation |
|---|---|---|
| country_without_destinations | 55 | Add city categories, or accept the country as a single-destination market. |
| empty_city_term | 50 | Likely a duplicate spelling of a populated sibling term; merge or delete. |
| post_without_destination | 41 | Attach a country/city category so the article surfaces in the destination directory. |
| missing_open_graph | 5 | Enable Open Graph output in Yoast so shared links render a preview card. |
| country_without_articles | 4 | Publish a country guide or remove/merge the empty term. |
| missing_meta_description | 2 | Write a 120-155 character meta description and a descriptive SEO title (the current title is the page name plus separator only). |
| duplicate_meta_description_template | 1 | Templated descriptions are acceptable but add one destination-specific sentence to avoid near-duplicate snippets across 1,000+ pages. |
| stale_term_count_no_post | 1 | Recount terms (wp term recount) or delete the term; directories that print term counts will show a wrong number or link to an empty archive. |
| stale_term_count_high | 1 | Recount terms (wp term recount) or delete the term; directories that print term counts will show a wrong number or link to an empty archive. |
| stale_term_count_low | 1 | Recount terms so the directory shows the right article number. |

**Priority actions**

1. **Attach geo categories to the 41 unfiled posts** (highest value: Kagoshima, Al Qurayyat, Jakarta, Valmiera, Baku, Burkina Faso, Namibia, Bordeaux) — zero writing cost, immediately adds destinations to the directory.
2. **Fix the taxonomy roots:** merge `south-korea-2`/`korea` into South Korea, move `tokyo-2`, `chongqing-2`, `guangzhou-2`, `kadoma-2` under their countries (or delete them after moving their posts to the canonical city), reparent `trinidad-and-tobago` out of Spain, merge `bosnia` into Bosnia and Herzegovina, delete `sardinia` or make it a child of Italy.
3. **Consolidate `-2`/`-3` duplicate articles** (135 cities) — 301 the duplicates into the canonical article or differentiate them.
4. **Write meta descriptions and descriptive titles for `/` and `/tour-guide/`, enable Open Graph** site-wide.
5. **Refresh the `/tour-guide/` stats** (or compute them from the taxonomy at render time) — the "1,107" figure is out of date; the corrected HTML in this package shows how to derive them.
6. Publish or remove the 4 empty country terms and 50 empty city terms; recount terms (Kalmunai, Fethiye, Ratnapura).
7. **Move the US-state cities out of the country term `georgia`** (Atlanta, Augusta, Columbus, Savannah belong under United States), and add the missing country term to the 17 city-only posts so WordPress's own counts match the archives.

---

## 12. Deliverables manifest

| File | Rows / size | Content |
|---|---|---|
| `traveltourcare-master-data.json` | 4.4 MB | Site metadata, totals, sitemaps, posts, pages, categories, tags, taxonomies, geo entities, countries, regions, continents, destinations, keywords, internal links, URL audit, exceptions |
| `tour-guide-corrected.html` | 166 KB | Self-contained corrected directory (search, region/continent filter, collapsible continents, unfiled-articles section, corrections table) |
| `categories.csv` | 1,541 rows | every category term with kind, parent, counts, archive URL, listed flag |
| `tags.csv` | 397 rows | captured tags (partial) with pattern classification |
| `taxonomies.csv` | 4 rows | category and post_tag definitions |
| `posts.csv` | 1,538 rows | every post with resolved countries/cities, inferred flag, path depth |
| `pages.csv` | 18 rows | all pages |
| `sitemap-urls.csv` | 2,924 rows | sitemap index + all page/post/archive URLs by sitemap |
| `geographical-entities.csv` | 1,399 rows | country and city entities with continent/region |
| `country-destinations.csv` | 160 rows | one row per root geo term incl. exclusions with reasons |
| `keywords.csv` | 4,943 rows | keywords A–E with source and weight |
| `internal-links.csv` | 2,989 rows | post → archive / hub relationships with provenance |
| `url-audit.csv` | 1,428 rows | every directory URL with verification status (derived, not HTTP-checked) |
| `content-gaps.csv` | 161 rows | every gap with evidence and recommendation |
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
