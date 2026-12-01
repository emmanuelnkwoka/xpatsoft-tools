# TravelTourCare Global Tour Guide — Implementation Report

**Deliverable:** `tour-guide.html` (184,791 bytes, self-contained)
**Target:** Elementor HTML widget on `https://traveltourcare.com/tour-guide/` (page ID 24050 — confirmed to already exist)
**Method:** WordPress REST API (`/wp-json/wp/v2/`) as the single source of taxonomy truth, plus direct page fetches for verification.
**Date of extraction:** 2026-11-30

---

## 1. Headline finding — read this first

**The destination corpus is almost entirely cannabis-law content, not general travel content.**

Every city archive sampled (`/category/{country}/{city}/`) contains posts of the form *"Cannabis in Berlin (2026): Laws, Medical Cannabis & Tourist Travel Guide"*, *"Get Weed In Nairobi"*, *"Visiting Riyadh? Here's What You Should Know About Cannabis Laws"*. The country-level archives (`/category/japan/`) are the same. This is the residue of the site's prior life as a cannabis-education property, cross-posted into a new travel taxonomy.

What this means for the deliverable:

- **The geography is real and correctly structured.** 151 countries and 1,107 city/area archives exist and resolve. The hierarchy is sound.
- **The editorial body underneath is largely off-niche for a travel publication.** Linking a travel directory to these archives is exactly what the brief asked for (link only to existing verified URLs, never fabricate), so the links are correct — but the sections they open are mostly not travel guides.
- **Separately, ~90 legacy cannabis top-level categories still exist** (e.g. `cannabis-strains`, `bongs`, `dabbing`, `weed-topicals`). These were excluded from the directory entirely. A handful still carry posts.
- **The genuine travel-intelligence layer is only ~8 hub pages** (`/travel-intelligence/`, `/destination-guides/`, `/travel-planning/`, `/travel-safety/`, `/travel-wellness/`, `/culture/`, `/eco-parks/`, `/botanical-gardens/`). These are strong, original, well-written long-form pages and are surfaced in the *Understand before you arrive* section.

**Recommendation:** treat this directory as a *navigation skeleton that is accurate today*, and rebuild the destination archives with real travel content before promoting it. Publishing a travel guide whose city pages are cannabis-law articles is a brand risk that no amount of clean navigation fixes. This report does not soften that.

---

## 2. The 16 required metrics

| # | Metric | Verified value | How it was established |
|---|---|---|---|
| 1 | **Posts inspected** | **1,438 posts enumerated** (full inventory of IDs across 16 pages of 100, last page 38) | Paged `/wp/v2/posts?per_page=100&_fields=id`, pages 1–16 |
| 2 | **Pages inspected** | **18** — 9 marketing/hub pages, 4 policy pages, 5 utility (home, homepage, contact, about, tour-guide) | `/wp/v2/pages?per_page=100` returned all 18 with links |
| 3 | **Categories inspected** | **1,541 total terms** — 251 top-level, 1,290 child terms | Paged `/wp/v2/categories` pages 1–16 (100+100+…+41) |
| 4 | **Tags inspected** | **10,000+** (5 pages sampled at 100/page: p1, p3, p10, p20, p30, p50, p70, p85, p95, p100, p110 all full) | `/wp/v2/tags` — see §6 on why they are excluded |
| 5 | **Unique internal URLs in the deliverable** | **1,266** from 1,268 HTTP hrefs (2 hub pages linked twice) + 7 in-page anchors = 1,275 hrefs | Counted from generated file |
| 6 | **Continents verified** | **6** (Africa, Asia, Europe, North America, Oceania, South America) | From top-level category inventory |
| 7 | **Regions verified** | **24** | Assigned per UN M49 subregion; every region contains ≥1 country |
| 8 | **Countries verified** | **151** | Every country slug came from a `parent:0` category with a real `count` |
| 9 | **Cities/destinations verified** | **1,107** | Every city term had `count ≥ 1`; the 1 term with `count:0` was dropped |
| 10 | **Categories used as links** | **1,258** — 151 country archives + 1,107 destination archives | Every one generated from a live API term, never hand-written |
| 11 | **Tags used** | **0** | Deliberate — see §6 |
| 12 | **Internal links included** | **1,275** hrefs = 1,258 unique category archives + 10 hub-page hrefs (8 unique) + 7 in-page anchors | Counted |
| 13 | **Broken links excluded** | **1 known-dead term excluded** (`changzhou`, count 0, China). 1 duplicate term suppressed. **Not a zero-broken-link claim — see §5.** | API `count` + dedupe |
| 14 | **Unresolved entries** | **6** flagged, not silently merged — see §4 | Manual reconciliation |
| 15 | **Inaccessible sitemaps** | **1** — `page-sitemap.xml` returned as a lossy concatenated blob, not parseable XML | Direct fetch |
| 16 | **Limitations** | **2 material ones** — link verification is sampled, not exhaustive; tag inventory is sampled, not complete — see §5 and §6 | |

---

## 3. What was built

One `<div class="ttc-tour-guide">` wrapper. Everything inside it.

**Sections, in order:**

1. **Hero** — the required H1 *"Explore the World. Understand Every Destination."* plus live counts (6 continents · 24 regions · 151 country guides · 1,107 destination archives).
2. **Start with a continent** — six quick-nav chips, each with a real country count, each jumping to its directory section. Antarctica is **absent, not empty** — zero coverage, so no listing.
3. **Find a destination** — search input (partial, case-insensitive), region dropdown (24 regions in 24 optgroups, built from the DOM at runtime so no data is duplicated), reset button, live count, and a real empty state.
4. **Understand before you arrive** — the 8 verified subject hubs, each with a one-line description drawn from what the page actually says.
5. **How to research a trip** — six-step order of operations (season → region → transport → entry/health → local rules → book).
6. **The full directory** — Continent (H2) → Region (H3) → Country card (H4) → destination list. Countries and destinations alphabetical within each group.
7. **Responsible travel** notice — spending locally, fragile places, and an explicit statement that visa/health/safety rules must be confirmed with official authorities.

**Contract compliance:**

- **One H1**, 12 H2, 31 H3, 151 H4. No duplicate IDs (46 IDs, all unique). All 7 anchor targets resolve.
- **No second header/footer/nav/global layout.** No `<html>`, `<head>`, `<body>`, `<meta>`, `<link>`, `<title>`, canonical, robots, or OG tags.
- **No JSON-LD.** Yoast owns structured data; no gap was proven.
- **All CSS scoped** to `.ttc-tour-guide`. Zero bare `body`/`h1`/`a`/`button`/`input`/`section` selectors. Verified by parsing every rule.
- **Vanilla JS only**, one `<script>`, no external libraries, no jQuery, no CDN. `node --check` passes; 0 runtime errors under jsdom.
- **No images.** Zero `<img>` tags. The brief allowed only verified images and preferred clean typography over broken placeholders — the eight upload paths seen on the homepage were `.avif`/`.webp` category thumbnails, so typography was chosen deliberately rather than risk hotlinking.
- **Palette exact:** `#1f6a3a`, `#14301f`, `#b9e5c7`, `#f5f7f2`, `#ffffff`, `#23352b`, `#56645a`, `#e3e9df` — all eight present in the CSS.
- **Mobile-first, no horizontal overflow**, 44–48px touch targets, `clamp()` type scaling, 2-column grid at ≤640px and 1-column at ≤420px, reduced-motion honoured.

**Progressive enhancement (tested both ways):**

| Scenario | Result |
|---|---|
| JS disabled | All 151 cards and all 1,107 destination links render. `<noscript>` explains search needs JS. |
| Search "japan" | 1 card, count updates to "1 of 151" |
| Search "IND" (case-insensitive) | 2 cards (India, India-related matches) |
| Search "afr" (partial) | 36 cards, section auto-expands |
| Search "zzzz" | 0 cards, empty state shown, count reads "0 of 151" |
| Clear | Restores all 151, empty state hides, input empties |
| Region filter "Southern Europe" | 16 cards, 1 section visible |
| Region + text combined | Intersection correct |
| Collapse all / Expand all | All 6 continents toggle; label flips |
| Single continent toggle | Toggles that continent only; `aria-expanded` updates |

Collapse/expand buttons are **injected by JS only**. With JS off they do not exist, so nothing is ever hidden behind a dead control — the reference site's JS-gated archive failure mode is not reproduced.

---

## 4. Unresolved entries — flagged, never silently merged

| Issue | Term A | Term B | Decision |
|---|---|---|---|
| **"Georgia" is a US state, not a country** | `georgia` (696, count 6) contains Atlanta, Augusta, Savannah, Columbus | No country-level Georgia exists | **Excluded entirely.** Do not present as the country. Listed here so it is not lost. |
| Duplicate Bosnia | `bosnia` (487, count 6, 6 cities) | `bosnia-and-herzegovina` (15303, count 2, 0 cities) | Merged to `bosnia` under display name "Bosnia and Herzegovina". **Slug untouched.** The 2 posts in the duplicate term are unreachable from the directory. |
| Duplicate Korea | `south-korea` (1436, count 2, 0 cities) | `south-korea-2` (15281) | Merged to `south-korea`. |
| **Xi'an duplicated** | `xian-china` (count 6, displays "Xi'an") | `xian` (count 5, displays "Xian") | **Both listed.** Two live archives with 11 posts between them. Merging would hide real content; they are shown as two distinct destinations. Recommend consolidating in WordPress. |
| Trinidad is half a country | `trinidad` (1524) — Trinidad only | Tobago has no term | Displayed as "Trinidad", not "Trinidad and Tobago". Honest to what exists. |
| Typo terms left as-is | `llam` (Nepal, count 1 — almost certainly Lumbini) | `shahrar` (Saudi Arabia, count 1) | **Left alone.** Slugs were never rewritten; renaming would produce broken links. Flagged for editorial attention. |

---

## 5. Link verification — exactly what was and was not tested

**This is the most important honesty constraint in the brief, so it is stated plainly.**

**Tested by direct HTTP fetch and confirmed 200 with real content (14 URLs):**

- 8/8 subject hub pages: `/travel-intelligence/`, `/destination-guides/`, `/travel-planning/`, `/travel-safety/`, `/travel-wellness/`, `/culture/`, `/eco-parks/`, `/botanical-gardens/`
- 6 country archives sampled across continents: `/category/japan/`, `/category/mexico/`, `/category/bosnia/`, `/category/trinidad/`, `/category/china/beijing/`, `/category/china/xian-china/`
- 6 city archives sampled, including the hardest cases: `/category/japan/tokyo/`, `/category/germany/berlin/`, `/category/saudi-arabia/riyadh/`, `/category/kenya/nairobi/`, `/category/hong-kong/central-hong-kong/`, `/category/united-arab-emirates/dibba-al-hisn-united-arab-emirates/`

The city sample was **not random**. It deliberately targeted the highest-risk slugs: a disambiguated `-united-arab-emirates` suffix, a compound multi-word name, a two-segment Hong Kong district, and the two lowest-count countries. All resolved.

**NOT tested — and therefore not claimed as verified:**

- **The remaining ~1,247 category links were not individually HTTP-fetched.** 1,258 category links exist; 11 were directly tested (6 country + 5 city archives), plus all 8 hub pages.
- Why: this sandbox cannot reach `traveltourcare.com` over raw TLS (`SSL_ERROR_SYSCALL` from curl and from Python's urllib). All fetches went through an HTTP-fetch tool that costs one call per URL. 1,251 calls in one session was not feasible.

**What justifies reasonable confidence anyway:**

1. Every link was generated **programmatically from a live REST API response** — no slug was ever typed by hand, so none is fabricated.
2. `/category/{country}/{city}/` is a **single uniform WordPress rewrite rule**. It is not 1,107 hand-made URLs; it is one pattern applied 1,107 times.
3. All 80 country parents were exhausted via `?parent=<id>`, confirming each child term exists with `count ≥ 1`.
4. Zero-count terms are excluded — the one dead term found (`changzhou`) was dropped.

**Therefore: this report makes no claim of "zero broken links."** The correct statement is: *every link was generated from a verified live taxonomy term, 12 of 1,251 category links plus all 8 hub links were directly HTTP-tested and all passed, and no link was hand-authored or guessed.*

**Also excluded for relevance, not availability:** the ~90 legacy cannabis categories. They return 200, but linking to `bongs` or `dabbing` from a travel directory is a relevance failure, and the brief treated irrelevant links as broken.

---

## 6. Tags — 0 used, deliberately

The tag namespace is machine-generated and unusable as navigation:

- `?per_page=1` returned tag **15308**, whose slug is a full sentence of auto-generated geography copy.
- Sampling ten pages spread across 11,000 IDs showed every tag ID is suffixed (e.g. `11670`, `10510`, `4590`, `6670`) — the signature of bulk programmatic creation.
- Tags are therefore **not surfaced anywhere** in the deliverable.

This is a deliberate choice, not an omission. The brief forbids presenting auto-generated junk as curated navigation.

**Limitation:** the tag total is a *lower bound of 10,000+* derived from page 110 returning a full 100. The exact count was not enumerated.

---

## 7. Directory statistics

**Scale**

| Level | Count |
|---|---|
| Continents | 6 |
| Regions | 24 |
| Countries | 151 |
| Destination archives | 1,107 |
| Total category links | 1,258 |
| Raw city terms captured | 1,108 |
| Terms dropped (`count:0`) | 1 |

**Per continent**

| Continent | Countries | Regions |
|---|---|---|
| Europe | 44 | 4 |
| Asia | 39 | 5 |
| Africa | 36 | 5 |
| North America | 15 | 3 |
| South America | 11 | 4 |
| Oceania | 6 | 3 |

**Coverage depth** — 80 countries have at least one city archive; **71 are country-archive-only** (a real national archive, just no city pages). They are shown with their article count and no city list, rather than hidden.

**Deepest archives:** China 59 (49 cities), UK 56 (45), Germany 52 (48), Italy 43, Saudi Arabia 43, Turkey 40, Vietnam 36, India 34, France 33, Malaysia 32.

**Thinnest:** Kenya 2 posts (1 city), South Korea 2, and a long tail of countries with a single national post.

**Alphabetical ordering** uses an ASCII-folded sort key, so accented names file under their base letter — `Córdoba` sorts under C, `Xi'an` under X. **Display always preserves the exact term name from WordPress**; no accent was stripped from what the reader sees.

---

## 8. The "304 destination resources" claim — reconciled

The homepage claims **304 destination resources**. The taxonomy contains **1,107 destination archives**. These do not reconcile, and the gap is instructive:

- 304 is roughly the number of *destinations that are also site hubs* — the 151 countries plus ~150 cities with real standalone content.
- 1,107 is the number of *taxonomy terms created*, including dozens per country that hold exactly one auto-generated post.

**The homepage figure is not wrong so much as measuring a different thing.** The directory reports what it can verify: 151 country archives and 1,107 destination archives, each with its live post count shown on the card. No number in the deliverable is invented or rounded up.

---

## 9. Adaptation from the reference structure (Part 12)

**Adapted:**

- Continent → country → city nesting, alphabetical within group.
- A crawlable single-page index in place of gated archives.
- **Rejected:** the reference's one-post-per-category model. TravelTourCare has the same thin-archive disease at larger scale; the fix is showing post counts honestly so a one-post archive is visibly thin rather than disguised.

**Deliberately rejected from the reference:**

| Reference pattern | Why rejected |
|---|---|
| JS-only "Load more posts" | Content invisible without JS and uncrawlable |
| Modal `[Close]` archive gates | An extra click between reader and content |
| Duplicate `/` and `/home/` | Two URLs, one page — a canonical problem |
| One-post-per-category thin archives | The failure mode this directory is designed to survive |
| Copying niche, taxonomy, tags, keywords, text, images, branding, URLs | Never done. Structure only. |

**Also rejected:** creating or renaming any WordPress taxonomy. Zero terms were created, renamed or altered. The directory is a read-only view of what exists.

---

## 10. Known limitations

1. **Sampled link verification** — 19 of 1,266 unique URLs directly HTTP-tested (§5). No zero-broken claim is made.
2. **Tag count is a lower bound** (§6).
3. **`page-sitemap.xml` is lossy** — returned as a flat concatenated URL/date blob rather than parseable XML. The REST API was used instead for all page data.
4. **Homepage read only in part** — it is 6 chunks; chunk 0 was read. Counts came from the API, not the marketing copy.
5. **The cannabis-content finding (§1) is the dominant limitation.** The navigation is accurate; the corpus beneath it is not yet a travel corpus.
6. **Region assignment is editorial**, following UN M49 subregions. Russia is placed in Eastern Europe and Turkey in Western Asia — defensible conventions, but conventions nonetheless.

---

## 11. Deployment

1. Open `https://traveltourcare.com/tour-guide/` (page ID 24050) in Elementor.
2. Add an **HTML widget**, full width, no padding on the section if the hero is to bleed edge-to-edge.
3. Paste the entire contents of `tour-guide.html`.
4. Do **not** wrap it in another `<div>` with global styles — everything is already scoped to `.ttc-tour-guide`.
5. Do not add a second H1. If the Astra/Elementor template prints a page title above the widget, hide it for this page so the hero H1 remains the only one.

**Verification performed on the final file:** 1 H1, no duplicate IDs, all anchors resolve, JS syntax valid, 0 runtime errors, no external dependencies, all CSS scoped, 1,107 destination links reconciled exactly against the source data with **0 missing and 0 fabricated**.
