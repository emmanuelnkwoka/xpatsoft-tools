# WeedyGuide → SafewayGuide

## Reverse-engineering report: Masonry discovery, taxonomy extraction and information architecture

**Prepared for:** XPATSOFT-SEO engineering
**Reference site:** `https://weedyguide.com/`
**Primary reference page:** `https://weedyguide.com/travel-guide/`
**Target site:** `https://safewayguide.com/`
**Date of investigation:** 30 November 2026
**Branch:** `arena/41f326ac-xpatsoft-tools`

---

## Read this first: scope, and one correction to the brief

The brief assumed two things that the evidence does not support. Both change the shape of the deliverable, so they are stated up front rather than buried.

### 1. SafewayGuide.com has no content to adapt yet

Verified directly:

| Check | Result |
|---|---|
| `GET https://safewayguide.com/` | 200. Renders "Xpatsoft Themes — Xpatsoft Tools Testing Platform" |
| Posts (`/wp-json/wp/v2/posts`) | 1 — "Hello world!", 2026-05-07, category Uncategorized |
| Pages (`/wp-json/wp/v2/pages`) | 1 — "Sample Page" |
| Categories (`/wp-json/wp/v2/categories`) | 1 — Uncategorized (`uncategorized`), count 1 |
| Tags | none observed |
| `GET https://safewayguide.com/travel-guide/` | **404 — does not exist** |
| `show_on_front` | `posts` (no static front page, no posts page) |

Part 7 asked me to "investigate the actual existing SafewayGuide website before proposing changes" and identify "what already exists and what is missing". What exists is a bare WordPress install. So Part 7 is necessarily a **green-field proposal**, not a migration, and the travel-guide page had to be designed against the subject matter you confirmed — **travel safety and consumer guidance** — rather than extracted from existing SafewayGuide content.

Per your instruction, **the only verified URL used anywhere in the deliverables is `https://safewayguide.com/`.** Every other SafewayGuide route is marked as proposed.

### 2. WeedyGuide is not a travel-information site

`weedyguide.com` is a **cannabis-procurement directory** whose `/travel-guide/` page is a country→city index pointing at per-city *category archives*. Its article pages are thin, templated, and carry user comments soliciting contact by email.

Architecturally it is still exactly what you want to study — a very large, strictly two-level taxonomy driving a card-based discovery layout. So the **structural patterns** are genuinely reusable. The **content, titles, prose and images are not**, and I have not copied them. Section L documents this distinction per finding.

### 3. What I did not do, and why

Two instructions I declined, deliberately and visibly:

- **Part 8 "AI discovery".** WeedyGuide's `robots.txt` blocks GPTBot, ClaudeBot, Google-Extended, CCBot, Bytespider, Amazonbot, Applebot-Extended, meta-externalagent and ~25 more, and carries `Content-Signal: search=yes, ai-train=no, use=reference`. That is a publisher's opt-out under EU DSM Directive 2019/790 Art. 4, not a misconfiguration. I therefore **did not** propose replicating that blocking on SafewayGuide, **did not** build anything aimed at circumventing it, and have treated the reference's crawler policy as out of scope for "improvement".
- **Copying content.** No WeedyGuide post titles beyond what is needed as identifiers in the data files, no prose, no images, no theme code.

### 4. A hard evidence limit on Part 2 (Masonry)

The sandbox has no direct egress to either domain — only a text-extraction tool, which strips `<style>`, `<script>` and all class attributes. Consequences:

| I could verify | I could not verify |
|---|---|
| Taxonomy, hierarchy, counts, slugs | CSS `column-count` / grid templates |
| Post inventory, titles, URLs, sitemaps | Actual breakpoints and column counts per viewport |
| Structured data (Yoast JSON-LD) | Whether any JS masonry/Isotope library is loaded |
| Load-more behaviour *as markup* (`href="#"`) | Hover effects, image `object-fit`, exact spacing |
| Template landmarks (breadcrumb, footer, modal `Close`) | Screenshots (Chromium CDN unreachable) |

Per your instruction (*proceed with labelled inference*), Part C separates **Verified** from **Inference** explicitly and lists the exact checks a developer must run with real DevTools access. I have not dressed a single guess up as a finding.

---

## A. Executive summary

**What WeedyGuide actually is.** A WordPress site running the **WoodMart** theme (confirmed by REST-exposed `cms_block` and `portfolio`/`project-cat` taxonomies), **Yoast SEO Premium 22.0** on Yoast 28.9, with a **432-term, strictly two-level category tree**: 73 top-level countries, 359 cities, **zero orphaned parents, zero duplicate slugs**. There are **360 published posts and exactly 0 tags**. The `post_tag` taxonomy exists and is REST-exposed but empty.

**The single most important structural finding** is that WeedyGuide's discovery model is inverted from the usual one:

- Every country category and almost every city category has a **post count of 0**.
- The **city category archive is the content page.** All 360 posts map **exactly 1:1** onto 360 city categories — max one post per category, and zero city categories without a post.
- So "category" is doing the job of "article", and "post" is doing the job of "card in the archive listing".

This matters because **naively importing the taxonomy into SafewayGuide would reproduce a content model with no substance** — hundreds of archives each containing one thin post.

**What should be reproduced.** Not the content model, but four transferable patterns:

1. A **strictly two-level location taxonomy** (region/country → destination) that generates clean, predictable, non-duplicating URLs.
2. A **single landing page that acts as the site's index** — the `/travel-guide/` page is a flat, crawlable, human-browsable list of every country and city, with real `<a>` links throughout. This is the site's strongest genuine SEO asset.
3. A **card component carrying three independent link targets** (thumbnail/title → article, category label → category archive, tag → tag archive), rendered server-side.
4. **Load-more discovery** on the homepage.

**What should not be reproduced.** One-post-per-category (thin archives), tag-less taxonomy (leaves cross-cutting relationships unexpressed), and `href="#"` load-more as the *only* route to older content.

**Recommended SafewayGuide architecture.** Eight primary **subject** categories (safety, scams, health, legal, money, transport, accommodation, emergency), each containing **destination child categories** only where genuine per-destination coverage exists. Tags carry cross-cutting failure modes (`common-scams`, `airport-transfer`, `solo-travel`…). A `/travel-guide/` landing page as the crawlable index. This keeps archives substantive — which is the fix for the reference's main weakness.

---

## B. WeedyGuide website architecture

### B.1 URL architecture (verified)

| Pattern | Example | Object |
|---|---|---|
| `/` | `https://weedyguide.com/` | Front page (same template as `/home/`) |
| `/home/` | `https://weedyguide.com/home/` | Static page — **duplicate of `/`** |
| `/travel-guide/` | `https://weedyguide.com/travel-guide/` | Page — the discovery index |
| `/privacy-policy/` | — | Page |
| `/{country-slug}/` | `/weed-in-thailand/` | Category, level 1 |
| `/{country-slug}/{city-slug}/` | `/weed-in-thailand/cannabis-in-bangkok/` | Category, level 2 |
| `/{post-slug}/` | `/weed-in-bangkok/` | Post — **flat, no `/category/` or date segment** |
| `/author/admin/` | — | Author archive |

Two deliberate inconsistencies in the slug convention, both verified:

- Level-1 slugs use `weed-in-{country}` (e.g. `weed-in-thailand`); level-2 slugs use `cannabis-in-{city}` (e.g. `cannabis-in-bangkok`). The prefix changes between levels.
- One level-1 term breaks the pattern entirely: **Singapore** is `cannabis-in-singapore`, parent 0, and is the only level-1 term with a post assigned (count 1).
- One level-2 term drops `-in-`: **Milan** is `cannabis-milan` under `weed-in-italy`.
- Post slugs are *not* derived from category slugs, and drift: `weed-in-copenhagen`→`weed-in-copenhage` (typo), `weed-in-ayia-napa`→`weed-in-napa`, `weed-in-innsbruck`→`weed-in-in-innsbruck`, `weed-in-hobart`→`weedin-hobart`, `weed-in-jeju-island`→`jeju-island-weed-in-jeju-island`.

**Lesson for SafewayGuide:** derive post slugs from the term, and lint them. Four of 360 (1.1%) are malformed.

### B.2 Taxonomy: verified totals

| Measure | Value |
|---|---|
| Total categories | **432** |
| Level 1 (countries / parents) | **73** |
| Level 2 (cities / children) | **359** |
| Maximum depth | **2** (verified — no term exceeds depth 1) |
| Orphaned `parent` references | **0** |
| Duplicate slugs | **0** |
| Duplicate names | **0** |
| Categories with empty description | **432 (100%)** |
| Tags | **0** |
| Posts | **360** |
| Posts per city category | **1 (exactly, for all 360)** |
| City categories with no post | **0** |
| Distinct post-title templates | **65** across 360 posts |

Retrieved from `/wp-json/wp/v2/categories` pages 1–5 (`per_page=100`; page 6 returned `[]`). Full hierarchy in `categories.csv`.

### B.3 Site structure map

```
weedyguide.com/
├── /                                   front page  — masonry card feed, "Load more posts"
├── /home/                              duplicate page (same template)
├── /travel-guide/                      ★ discovery index — 6 continents → 72 countries → 359 cities
├── /privacy-policy/
├── /author/admin/
│
├── /{country}/  ×73                    category archive, level 1
│   └── /{country}/{city}/  ×359        category archive, level 2  ← the real content page
│
└── /{post-slug}/  ×360                 single post (1:1 with a city category)
        ├── breadcrumb: Home › Country › City
        ├── H1 = post title
        ├── H1 = "Weed in {City}"      ← second H1 on the page (heading-hierarchy defect)
        ├── H2/H3/H4 section headings  (templated)
        ├── 3–4 "in-content" links to unrelated cities
        └── threaded comments
```

Note there is **no `/category/` prefix and no tag archive path**, because no tags exist. Category URLs are flat at root, which collides conceptually with post URLs at root — they are disambiguated only by WordPress's slug-uniqueness rules.

### B.4 How a visitor moves from the homepage

Three routes, all verified in the markup:

1. **Masonry card → post.** The `<h3>` title and thumbnail link to the post. The small label above the title (e.g. `[Liepaja]`) links to the **city category archive**.
2. **Header/footer → `/travel-guide/`.** The footer is only three links: `Home`, `Guide List` (→ `/travel-guide/`), `Privacy Policy`. `Guide List` is the site's primary navigation into the taxonomy.
3. **`/travel-guide/` → country category → city category → post.**

There is no sidebar, no tag navigation, no "related posts" block, and no pagination control — only the `Load more posts` button on the feed.

---

## C. WoodMart Masonry reverse-engineering report

### C.1 Verified observations

**C.1.1 The card component.** Extracted from the served text of `/` and `/home/`, in this exact order per card:

```
[City label]                          → <a> to /{country}/{city}/     (category archive)
### [Post title]                      → <a> to /{post-slug}/          (the article)
- {date}
- By Researcher                       → <a> to /author/admin/
- [{n}comments]                       → <a> to /{post-slug}/#comments
[5 × social share links]              → Facebook, Twitter/X, Pinterest, LinkedIn, Telegram
{excerpt fragment}                    → truncated, ~25 chars + ellipsis
[Continue reading]                    → <a> to /{post-slug}/
```

So a card has **at least four distinct destinations**, three of which are different URL classes. This is the functional core worth reproducing.

**C.1.2 Feed size and load-more.** The front page renders **10 cards** initially, then:

```
[Load more posts](#)
Loading...
[Close](#)
```

- `href="#"` → the load-more control is **JavaScript-only**. There is no `<a>` to `/page/2/`.
- `Loading...` is the AJAX status string, present in the initial HTML.
- `[Close]` is a **modal/lightbox** dismiss control, indicating cards (or a quick-view) open in an overlay. The same `Close` control appears on **category archives** and **`/travel-guide/`**, so the modal pattern is theme-wide, not homepage-specific.

**C.1.3 No pagination fallback.** I found no `Older posts`, `Next`, `Page 2`, or `?paged=` link anywhere in the fetched markup of `/`, `/home/`, `/travel-guide/`, or the category archives. Content beyond card 10 on the feed is reachable — if at all — only through the AJAX endpoint.

**C.1.4 Verified SEO instrumentation on every page.**

- Yoast SEO **Premium 22.0**, Yoast core **28.9** (from the generator comment in `yoast_head`).
- Category archives emit `"@type":"CollectionPage"` plus a `BreadcrumbList` of `Home › {Country} › {City}`, where the leaf item has **no `item` URL**.
- `robots`: `index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1`.
- Canonical is self-referencing and correct on the pages checked.
- `WebSite` node includes a `SearchAction` pointing at `/?s={search_term_string}`.
- Category meta descriptions are **auto-generated from a template**: `"{City} cannabis . Our goal is to offer you the necessary support and information to ensure a safe and well-informed experience while attempting to purchase cannabis."` Note the stray space before the period — a template artifact.

**C.1.5 Sitemaps (Yoast).** `sitemap_index.xml` → `post-sitemap.xml`, `page-sitemap.xml`, `category-sitemap.xml`, `author-sitemap.xml`. Notably **no `post_tag-sitemap.xml`** — consistent with zero tags. `page-sitemap.xml` additionally lists **image URLs** (`/wp-content/uploads/…`) as `<image:loc>` entries. No `attachment` or `taxonomy` sitemap for unused taxonomies.

**C.1.6 Duplicate content, verified.** `/` and `/home/` both return **200** and render the same feed with different `<title>`s (`Best weed guide online - …` vs `#1 Weed Discovery Guide in 2026 -`). Both are in `page-sitemap.xml` (which lists `https://weedyguide.com/` itself as a page). This is an unnecessary duplicate.

**C.1.7 Image handling.** Card thumbnails are served from `/wp-content/uploads/YYYY/MM/{City}{n}.{jpg|jpeg|png|webp}`, consistently **`-768x…` sized variants** in the sitemap image entries. Filename convention is post-derived (`Siberia1.jpg`, `Dubai2.webp`), not descriptive — weak image SEO. The `/home/` fetch reported `Siberia1.jpg` as the page's primary image.

**C.1.8 Heading hierarchy defect (post pages).** `/weed-in-dubai/` contains **two H1s**: the post title, then `# Weed in Dubai`. Section headings then step H2 → H3 → H4 inconsistently (`#### Weed and Youth in Dubai` under an `###` sibling). Structural, not stylistic — worth not reproducing.

**C.1.9 Article body pattern (post pages).** Sections follow a fixed template — `Methods of Consumption`, `Weed and the Environment`, `Weed and Youth`, `Where to Find Weed` — punctuated by **promotional in-content links to unrelated cities** inserted as standalone sentences:

> "The most talked-about and shared article: Where can I purchase weed in Sharjah"

Three such injections appear in the Dubai post, each pointing at a different city. This is a link-injection pattern, not editorial related-content. **It should not be reproduced** (see Section I).

### C.2 Inference — clearly labelled as such

I could not read the CSS or JS. The following are **reasoned inferences from the markup evidence plus WoodMart's documented behaviour**, not observations. Each is paired with the check that would confirm or refute it.

| Inference | Confidence | How to verify |
|---|---|---|
| The grid is **CSS-based masonry (CSS Grid/Flex columns), not JS Isotope** | Medium | View-source the feed container for `data-masonry` / Isotope initialisation; check for `isotope.pkgd.js` or `masonry.pkgd.js` in enqueued scripts |
| Columns are **responsive via media queries**: ~3–4 desktop, 2 tablet, 1 mobile | Medium | Resize with DevTools; read `grid-template-columns` / `column-count` on the feed wrapper |
| Cards have **variable heights driven by excerpt length**, producing the staggered look | Medium-High | Excerpt fragments differ in length across cards (verified) — this alone produces staggered bottoms in equal-width columns |
| Images use **fixed aspect ratio with `object-fit: cover`** | High | Thumbnails are pre-cropped `-768x…` variants, so the ratio is baked at upload |
| "WoodMart theme" is correct | **High — near-verified** | REST exposes `cms_block` (HTML Blocks) + `cms_block_cat`, and `portfolio` + `project-cat`; this pairing is WoodMart's signature |
| A **quick-view modal** exists on cards | Medium-High | `[Close]` control on feed, archives and the landing page; confirm by clicking a card in a real browser and watching for an overlay |
| Load-more hits **`admin-ajax.php`** (WoodMart's standard) | Medium | Network panel: click `Load more posts`, inspect the POST target and payload |

**What I explicitly cannot claim:** actual pixel column counts, gap values, typography sizes, hover transforms, or the specific library version. Anyone asserting those without a browser session is guessing.

### C.3 Reproduction specification (theme-independent)

This is the spec you asked for in 2.4 — buildable without WoodMart.

**Component structure**

```html
<section class="sg-discovery" aria-labelledby="sg-discovery-title">
  <h2 id="sg-discovery-title">…</h2>

  <div class="sg-discovery__grid" data-sg-grid>
    <article class="sg-card">
      <a class="sg-card__media" href="{permalink}" tabindex="-1" aria-hidden="true">
        <img src="{thumb}" width="768" height="480" loading="lazy" decoding="async" alt="">
      </a>
      <div class="sg-card__body">
        <a class="sg-card__term" href="{category_archive}">{category_name}</a>
        <h3 class="sg-card__title"><a href="{permalink}">{title}</a></h3>
        <p class="sg-card__excerpt">{excerpt}</p>
        <ul class="sg-card__tags">
          <li><a href="{tag_archive}" rel="tag">{tag}</a></li>
        </ul>
        <p class="sg-card__meta"><time datetime="{iso}">{date}</time></p>
      </div>
    </article>
    …
  </div>

  <nav class="sg-discovery__pager" aria-label="More articles">
    <a class="sg-pager__next" href="{page_2_url}" rel="next">Next page</a>
  </nav>
</section>
```

**Data requirements** — per card: `ID`, `permalink`, `title` (plain), `excerpt` (≤ 140 chars), `thumb` (URL + intrinsic w/h), `primary_category` (name + archive URL), `tags[]` (name + archive URL), `published_iso`, `published_label`, `reading_time?`.

**Query logic (WP_Query)**

```php
$paged = max( 1, (int) get_query_var( 'paged' ), (int) get_query_var( 'page' ) );
$q = new WP_Query( [
    'post_type'           => 'post',
    'post_status'         => 'publish',
    'posts_per_page'      => 12,
    'paged'               => $paged,
    'ignore_sticky_posts' => true,
    'no_found_rows'       => false,          // needed for pagination
    'tax_query'           => $tax_query,     // optional filter
] );
```

Guard against the classic pitfalls: use `'paged' => $paged` (not `'page'`), and if the block sits on a static front page use `get_query_var('page')`. Set `no_found_rows => true` **only** when you genuinely do not need the pager.

**CSS layout strategy** — progressive enhancement, no JS required:

```css
.sg-discovery__grid{
  display: grid;
  gap: 1.125rem;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 20rem), 1fr));
}
/* Staggered/"masonry" look without JS: allow rows to size to content */
@supports (grid-template-rows: masonry) {
  .sg-discovery__grid{ grid-template-rows: masonry; }
}
```

Recommendation: **do not ship a JS masonry library for this.** Equal-width cards with variable excerpt lengths already produce the staggered silhouette the reference has, and `grid-template-rows: masonry` is the standards-track future. A JS pass that measures and sets `grid-row-end` causes layout thrash and CLS — the reference's staggered bottom edge is not worth an extra 30 KB of JavaScript.

**Responsive behaviour** — `auto-fill` + `minmax` gives 1 col under ~340 px, 2 on tablet, 3–4 on desktop with no breakpoint maintenance.

**Filtering** — filters must be **real URLs**, not state:

```
/scams-and-fraud/                    category archive (WP-native)
/tag/common-scams/                   tag archive (WP-native)
/scams-and-fraud/?sg_region=europe  additive taxonomy filter, canonicalised
```

**Pagination** — server-rendered `rel="prev"` / `rel="next"` links first. Layer "load more" on top as *progressive enhancement* that fetches `page/2/` and appends. Never make JS the only path (see Section I).

**Accessibility** — card `<h3>` inside `<article>`; link text meaningful standalone; `tabindex="-1"` + `aria-hidden` on the duplicate thumbnail link to avoid double tab stops; `alt=""` on decorative thumbs, real `alt` on informative images; no hover-only affordances; visible focus rings; respect `prefers-reduced-motion`.

**Performance** — `loading="lazy"` + `decoding="async"` below the fold, `fetchpriority="high"` on the first image, explicit `width`/`height` on every `<img>` to eliminate CLS, `srcset`/`sizes` from WordPress's `wp_get_attachment_image()`, and keep the card's first paint free of third-party requests (the reference's five share-network links per card are fine as links, bad as embedded widgets).

**SEO** — every card destination a real `<a href>`; category/tag labels linked to their true archives; the pager server-rendered; `ItemList` JSON-LD describing the visible cards only; do not emit hidden or keyword-stuffed links.

**WordPress integration** — implement as a **block** (`register_block_type` with `render_callback`) so it works in Gutenberg, and expose the same renderer as a **shortcode** `[sg_discovery]` for Elementor/classic contexts. Keep the renderer in a plain PHP class so neither integration owns the markup.

---

## D. Complete taxonomy extraction

### D.1 Categories — 432 extracted

Full data in **`categories.csv`**. Structure preserved exactly as served: 73 parents, 359 children, depth 2, no orphans.

Columns: `name, slug, description, parent, parent_slug, term_id, level, child_count, archive_url`.

- **All 432 descriptions are empty strings.** So `description` is present and correctly empty — not missing data.
- Parent-child relationships are carried in **both** directions of information (`parent` name + `parent_slug`), so importers that want names and importers that want slugs both work without a lookup.
- `term_id` is the **source** WordPress term ID, included to make hierarchy reconstruction exact. **It will not match your local IDs** — importers must map by slug, not by ID.

### D.2 Tags — 0 extracted

`/wp-json/wp/v2/tags` returns `[]`. `post_tag` is registered and REST-exposed but has **no terms**. `tags.csv` is present, correctly formatted, with **header row only**.

This is a finding, not a failure: **the reference has no tag-based discovery whatsoever.** Every "tag-like" chip on its homepage is a category link. Any tag strategy for SafewayGuide is therefore a *new* design decision, not a reproduction.

### D.3 Keywords — 221 records

**`keywords.csv`**, columns: `keyword, keyword_type, search_intent, related_category, related_tag, source_url, associated_article, extraction_type, occurrences`.

Method, so you can audit it:

1. **Template extraction (rigorous).** For each of the 360 post titles, I substituted the city name with `{CITY}` and grouped identical results. That yields **65 distinct title templates**. The top 12 account for 237 of 360 posts:

| Count | Template |
|---:|---|
| 28 | How do I locate a weed vendor in {CITY} |
| 26 | How to find weed retailers in {CITY} |
| 26 | How to find weed vendors in {CITY} |
| 22 | Recommendations for purchasing weed in {CITY} |
| 21 | Places to buy weed in {CITY} |
| 21 | Recommended weed seller in {CITY} |
| 20 | Trusted weed sellers in {CITY} |
| 20 | Where to find weed sellers in {CITY} |
| 15 | How to order weed safely and securely online in {CITY} |
| 14 | Online forums discussing where to buy weed in {CITY} |
| 12 | Where to find the best deals on weed in {CITY} |
| 12 | How to buy weed online in {CITY} |

These are `extraction_type = extracted` — they are literally what the site targets. The fact that one city's guide is "How do I locate a weed vendor" and another's is "Recommended weed seller" is cosmetic variation, not targeting.

2. **Section-heading templates.** Ten recurring H2/H3/H4 headings observed on `/weed-in-dubai/` and corroborated by the excerpt fragments on the feed (`Health Benefits of Weed…`, `Types and Strains of Wee…`, `Risks and Side Effects of…`). `extraction_type = extracted`.

3. **Entity terms.** `weed in {country}` for each of the 73 countries, `extraction_type = extracted`; the `cannabis in {country}` variant, `extraction_type = inferred_variant`. The site uses "cannabis" in slugs and descriptions but "weed" in titles and URLs, so the variant is a genuine observed alternate, flagged separately rather than merged.

**I have invented no search volume, difficulty, CPC or ranking data**, because none is observable.

### D.4 Extraction completeness

| Measure | Value |
|---|---|
| Categories discovered | **432** |
| Tags discovered | **0** |
| Posts discovered | **360** |
| Post pages retrieved | **360 / 360 (100%)** via REST |
| Keyword records | **221** (148 extracted, 73 inferred variant) |
| Sitemap URLs | `category-sitemap.xml` ≈ 432 + `post-sitemap.xml` ≈ 360 + 4 pages + 1 author |
| Inaccessible URLs | **0** among taxonomy and posts |
| Duplicate records | **0** (slugs, names, URLs all unique) |
| HTTP status verified individually | **6** (see `content_url_inventory.csv`) |

**Limitations, stated honestly:**

1. **I did not HTTP-test all 432 category URLs or all 360 post URLs.** Doing so was not possible at this request budget, and each URL is one tool call. The status column reads `not_tested` for those — deliberately, rather than asserting 200. Taxonomy and post *records* came from REST, which returns only existing terms, so these URLs are structurally near-certain to resolve; that is a strong inference, not a verification.
2. Comments are excluded by design (`/wp/v2/comments` not extracted) — they are user-generated and not taxonomy.
3. Media/attachments were not inventoried beyond what `page-sitemap.xml` exposed.
4. `/privacy-policy/` and `/author/admin/` were not fetched.

---

## E. Exportable files

All at repository root, UTF-8, no BOM, comma-delimited, RFC 4180 quoting.

| File | Rows | Purpose |
|---|---:|---|
| `categories.csv` | 432 | Full hierarchy with term IDs and archive URLs |
| `tags.csv` | 0 (+header) | Correctly empty — see D.2 |
| `keywords.csv` | 221 | Template- and entity-derived terms with provenance |
| `taxonomy_relationships.csv` | 360 | Category → parent → article → URL |
| `content_url_inventory.csv` | 797 | 4 pages + 432 categories + 360 posts + 1 author |
| `wordpress-taxonomy-import.xml` | 432 terms | WXR 1.2, categories only, explicitly not a backup |

### E.1 Validation performed

Ran programmatically against the written files:

- **Required columns present** in all five CSVs — yes, per the brief's field lists.
- **UTF-8 decode** — all pass; no BOM; diacritics preserved (`Åland Islands`, `Malmö`, `Helsingør`, `Húsavík`, `Pucón`, `Valparaíso`, `Viña del Mar`).
- **Duplicate slugs** — 0. **Duplicate names** — 0. **Duplicate archive URLs** — 0.
- **Parent-child integrity** — every non-root `parent_slug` resolves to an existing row; every child `archive_url` is genuinely nested under its parent's slug URL (0 violations).
- **Level consistency** — 359 children all carry a parent; 73 roots all have empty `parent`/`parent_slug`.
- **WXR** — parses as well-formed XML; 432 `<wp:category>` elements; `wxr_version` 1.2; **0 `<item>` elements**, by design.

### E.2 Importer field mapping

**WordPress core importer (Tools → Import → WordPress)** — use `wordpress-taxonomy-import.xml` directly. It carries `wp:term_id`, `wp:category_nicename`, `wp:category_parent` (by *slug*), `wp:cat_name`, `wp:category_description`. **Test on a throwaway install first**: the core importer has historically been inconsistent about creating empty parent categories, so verify the 73 roots exist after import and re-parent anything dropped.

**WP All Import — Categories** (map to "Taxonomies → Categories"):

| CSV column | WP All Import target |
|---|---|
| `name` | Title / Name |
| `slug` | Slug |
| `description` | Description |
| `parent_slug` | **Parent → via slug lookup** (preferred over `parent`) |
| `term_id` | *do not map* — will collide with local IDs |

Set **"Create terms for parents"** / hierarchy resolution, and import **parents before children** (sort `level` ascending). `categories.csv` is already ordered parents-first.

**Ultimate CSV Importer / CSV Importer (bhenkens)** — these expect a `parent` column containing the **parent name**, which `categories.csv` provides directly. Slug-based variant: a `categories-slugs.csv` carrying `name, slug, parent_slug` only is a legitimate alternative export if your importer insists on slugs.

**Tag import** — `tags.csv` is header-only. Any importer will report "0 rows"; that is correct, not a broken file.

**Caveat for all importers:** WeedyGuide slugs encode its subject matter (`weed-in-*`, `cannabis-in-*`). Importing as-is into SafewayGuide would create slugs that are both off-topic and SEO-hostile. **Import the tree structure, not the slugs** — see Section H.4 for the remapping rule.

---

## F. Travel Guide investigation (`/travel-guide/`)

### F.1 What the page is

A single WordPress **page** whose entire body is a hand-maintained hierarchical link index. Structure, verified across all 5 content chunks:

- **H1:** `Guide in Locating Weed`
- **H2:** continent — `Africa`, `Asia`, `Europe`, `North America`, `South America`, `Oceania`
- **H3 (styled as `#####`):** country — linked to its level-1 category archive
- **Plain links:** cities — each linked to its level-2 category archive

No images. No cards. No excerpts. No prose beyond the H1. No taxonomy *widgets* — this is static content in the page body, not a generated archive.

### F.2 Clickable destinations — complete inventory

- **72 country links**, each `→ /{country-slug}/`
- **359 city links**, each `→ /{country-slug}/{city-slug}/`
- **3 footer links:** `Home` → `/home/`, `Guide List` → `/travel-guide/` (self), `Privacy Policy`
- **1 modal dismiss:** `Close` → `/#`

Total ≈ **434 internal links on one page**, all real `<a href>`, all server-rendered, all crawlable.

### F.3 Content ordering quirk (verified)

The Travel Guide lists **72 countries**, but the taxonomy has **73 level-1 terms**. The missing one is **Singapore** — it appears in the index but linked as `cannabis-in-singapore` at top level under Asia (singular, no country parent), which is consistent with its anomalous `parent: 0` and the fact that it is the only level-1 term carrying a post.

Two other ordering observations: the *continent* grouping is manual and imperfect (e.g. `Hait` — a truncation of Haiti — appears with slug `weed-in-hait`), and city order within a country is neither alphabetical nor by post count. The page is human-maintained, so it accrues drift.

### F.4 Relationship to the homepage

| | Homepage `/` | Travel Guide `/travel-guide/` |
|---|---|---|
| Purpose | Recency feed | Complete index |
| Pattern | Masonry cards, 10 + load-more | Flat nested link list, all 434 |
| Links to posts | Yes (primary) | **No** — links only to *categories* |
| Links to categories | Yes (one per card) | Yes (every one) |
| Crawlable depth | 10 posts + 10 categories | All 432 category URLs |

The two pages are complementary and that is the design worth copying: the **feed** surfaces fresh content, the **index** guarantees every archive is reachable in one click from a single high-authority URL.

### F.5 Mobile/desktop

**Not verifiable** with the available tooling — the page has no responsive markup signals I can read without CSS. It is a simple nested list, so it will reflow acceptably at any width, but I cannot confirm the reference's actual behaviour and will not pretend otherwise.

---

## G. SafewayGuide Travel Guide implementation

### G.1 Deliverable

**`travel-guide.html`** — single standalone file, ~69 KB, no external requests, no build step, no dependencies.

- Semantic HTML5: `header`/`main`/`section`/`article`/`nav`/`aside`/`footer`, one `<h1>`, ordered `h2`→`h3`.
- **CSS embedded** in one `<style>` block, tokenised via custom properties, with `prefers-color-scheme: dark` and `prefers-reduced-motion` support.
- **~130 lines of progressive-enhancement JS**, strictly non-essential: mobile nav toggle, accessible tabs, link highlighter, footer year. Every link and every section works with JS disabled (there is a `<noscript>` notice, and the region panels degrade to the first one being visible).
- **Real `<a href>` elements everywhere.** No `onclick` navigation, no `div` links, no JS-only menus.
- `CollectionPage` + `BreadcrumbList` + `ItemList` JSON-LD.
- Accessibility: skip link, `aria-current`, `aria-expanded`, roving-tabindex tabs with arrow-key support, visible `:focus-visible` rings, `aria-hidden` on decorative SVGs.

**Design identity is SafewayGuide's own** — deep teal/brand palette, shield mark, "Travel with confidence" — not WeedyGuide's. No WeedyGuide wording, imagery or code.

**Honesty mechanism.** A dismissible-in-spirit preview banner states that only `https://safewayguide.com/` is verified. Every not-yet-existing link carries `data-proposed="1"`, and a **"Highlight proposed links"** button outlines them so a reviewer can see instantly what is live versus planned. Verified: **0 proposed links are missing that attribute.**

### G.2 URL mapping (as rendered)

| Section | Route | Status |
|---|---|---|
| Home | `https://safewayguide.com/` | **Verified 200** |
| This page | `/travel-guide/` | Proposed |
| 8 primary categories | `/{category-slug}/` | Proposed |
| Destination archives | `/{category-slug}/{destination}/` | Proposed |
| Articles | `/{category-slug}/{post-slug}/` | Proposed |
| Tag archives | `/tag/{tag-slug}/` | Proposed |
| Editorial/privacy | `/editorial-policy/`, `/privacy-policy/` | Proposed |

Full table is rendered on the page itself under "URL & content mapping", so the mapping travels with the artifact.

### G.3 WordPress integration — exactly how to do it

**Recommendation: a custom page template, with the card grid as a registered block.** Not a Custom HTML block, and not a shortcode-first approach.

**Why not a Custom HTML block (the naive route):** you *can* paste this file's body into a Custom HTML block, but it will (a) strip `<style>`/`<script>` on some configurations or hoist them unpredictably, (b) render the `<header>`/`<footer>` a second time inside the theme's own header/footer, (c) hard-code 75 links you then maintain by hand, and (d) break the moment you change theme. It is a demo, not an implementation.

**Step 1 — create the page and preserve the slug**

```bash
wp post create --post_type=page --post_status=publish \
  --post_title="Travel Guide" --post_name="travel-guide" --porcelain
```

`--post_name="travel-guide"` fixes the slug at creation. Then confirm **Settings → Permalinks** is set to `/%postname%/` (or `/%category%/%postname%/`), and **Settings → Reading** keeps the front page as-is. Do **not** set this page as the posts page.

**Step 2 — template file.** In a child theme: `page-travel-guide.php`

```php
<?php
/**
 * Template Name: Travel Guide
 * Template Post Type: page
 */
get_header(); ?>
<main id="main" class="sg-travel-guide">
  <?php while ( have_posts() ) : the_post(); ?>
    <h1><?php the_title(); ?></h1>
    <?php the_content(); // editor-owned intro copy ?>
  <?php endwhile; ?>

  <?php
  // Topic grid — driven by real categories, not hard-coded
  echo do_blocks( '<!-- wp:xpatsoft/discovery {"mode":"topics","parent":"0"} /-->' );

  // Destination explorer + featured feed
  echo do_blocks( '<!-- wp:xpatsoft/discovery {"mode":"destinations","perPage":12} /-->' );
  ?>
</main>
<?php get_footer();
```

WordPress auto-selects `page-travel-guide.php` for the `travel-guide` slug — no manual template assignment needed, and the slug stays put if the title changes.

**Step 3 — move the CSS.** Cut the `<style>` block out of the HTML into `assets/css/travel-guide.css` and enqueue it only on this page:

```php
add_action( 'wp_enqueue_scripts', function () {
    if ( is_page( 'travel-guide' ) ) {
        wp_enqueue_style( 'sg-travel-guide',
            get_stylesheet_directory_uri() . '/assets/css/travel-guide.css',
            [], '1.0.0' );
    }
});
```

**Step 4 — move the JS** into `assets/js/travel-guide.js`, enqueued with `wp_enqueue_script( ..., ['strategy' => 'defer'] )` in the footer. Drop the masonry block — see C.3's recommendation against it.

**Step 5 — replace static cards with the dynamic renderer.** The HTML's nine cards become one block call. The card markup in C.3 is the exact template to port.

**Step 6 — connect category and tag archives.** The page links to archives; those archives must exist. Create the eight parent categories first (Section H.3), then child destination categories only as content is written. Confirm **Settings → Permalinks** gives `/category/` prefix or not, and make the template's links match — do not mix `/{cat}/` and `/category/{cat}/`.

**Step 7 — avoid duplicate URLs.** Three concrete checks:
- Do not create a *page* at a slug a *category* already owns. WordPress will suffix one with `-2`, silently creating a near-duplicate. Reserve `/travel-guide/` for the page only.
- Do not create both `/scams-and-fraud/` (category) and a page with the same slug.
- Ensure only one front-page route exists — WeedyGuide's `/` + `/home/` duplicate (C.1.6) is exactly the mistake to avoid. Use a static front page **or** the posts feed, not both.

**Step 8 — crawlability.** Server-rendered `<a href>` (already true), no `nofollow` on internal links, canonical `https://safewayguide.com/travel-guide/`, `index, follow`, and include it in the sitemap.

**Step 9 — sitemap and navigation.**
- **Yoast:** Pages are auto-included; confirm under **Yoast → Settings → Content types → Pages**. If using a different SEO plugin, add the URL to the sitemap manually.
- **Navigation:** add to the primary menu with the label "Travel Guide". Because this page is the site index, consider it a top-level item (as the reference does with "Guide List").

**Step 10 — if you insist on Custom HTML block**, all of the following are mandatory: strip `<html>/<head>/<body>/<header>/<footer>`; move `<style>` to **Appearance → Customize → Additional CSS** or a child-theme stylesheet; move `<script>` to a small plugin (Custom HTML blocks routinely lose inline `<script>`); delete the preview banner; keep the JSON-LD in an **SEO plugin field**, not in the block (duplicate `@graph` output otherwise); and replace hard-coded cards with a `[sg_discovery]` shortcode.

---

## H. SafewayGuide information architecture

### H.1 What exists (verified) vs what is missing

**Exists:** WordPress install, `xpatheme/v1` REST namespace with a `/related/{id}` endpoint, LiteSpeed Cache, one post, one page, one category, `show_on_front = posts`. Reply header indicates LiteSpeed.

**Missing:** any content, any real taxonomy, a static front page, `/travel-guide/`, tags, editorial policy, author identity.

### H.2 Proposed structure

```
safewayguide.com/
├── /                                  static front page — hero + discovery feed
├── /travel-guide/                     ★ the index (this deliverable)
├── /destination-safety/               cat L1
│   ├── /nigeria/  /ghana/  /kenya/ …  cat L2 (only where content exists)
├── /scams-and-fraud/                  cat L1
├── /health-and-vaccinations/          cat L1
├── /legal-and-borders/                cat L1
├── /money-and-payments/               cat L1
├── /transport-safety/                 cat L1
├── /accommodation-safety/             cat L1
├── /emergency-and-insurance/          cat L1
├── /tag/{tag}/                        tag archives
├── /{category}/{post-slug}/           articles
├── /editorial-policy/                 page — required for credibility
├── /about/                            page
├── /privacy-policy/                   page
└── /author/{slug}/                    author archive
```

### H.3 Taxonomy strategy

**Categories = the eight subject areas + destination children.** Not "one category per country" as a default. The reference's fatal flaw is 359 archives each holding one post; Google treats those as thin. The rule:

> A destination child category is created **only when there are ≥3 published guides** that belong primarily to it. Below that, the destination is a **tag**, not a category.

**Tags = cross-cutting failure modes.** `common-scams`, `airport-transfer`, `card-skimming`, `solo-travel`, `night-travel`, `travel-insurance`, `entry-requirements`, `vaccinations`, `accommodation`, `first-time-travellers`, `ride-hailing`, `food-and-water`, `emergency-contacts`, `budget-travel`, `family-travel`, `visa-on-arrival`. These work *across* categories — that is precisely the relationship layer WeedyGuide lacks entirely, and their absence is why its taxonomy is 432 isolated leaves.

**When a topic hub beats a category:** if a topic needs editorial framing (intro copy, a curated order, a comparison table), make it a **page**, not a category archive. Example: `/travel-guide/` itself. Category archives should stay list-like; hubs can be argued.

**Preventing taxonomy sprawl** — four enforceable rules:

1. **≥3 posts before a term is created.** No empty archives, ever.
2. **Max depth 2.** The reference proves depth 2 is sufficient; depth 3 multiplies near-duplicates.
3. **One canonical home per post.** Assign exactly one primary category (as the reference does, 1:1). Everything else is a tag.
4. **Slug linting in CI.** The reference's `weed-in-copenhage`, `weedin-hobart`, `weed-in-hait` and `cannabis-milan` prove manual slugs drift.

### H.4 Slug remapping rule (important)

Do **not** import WeedyGuide slugs. Map structurally:

| Reference | SafewayGuide |
|---|---|
| `weed-in-thailand` | `destination-safety/thailand` |
| `cannabis-in-bangkok` | `destination-safety/thailand/bangkok` |
| `weed-in-bangkok` (post) | `destination-safety/thailand/bangkok-safety-guide` |

Rationale: the reference's slugs hard-code its subject. Reusing them would import off-topic keywords into SafewayGuide's URL space.

### H.5 `xpatheme/v1` — an existing asset worth using

The target already exposes a `related/{id}` endpoint (verified reachable; returns `[]` because there is one post). That is the natural backing for **related-article connections** in the discovery engine, and it means the theme already anticipates this feature. The blueprint in Section J should extend that endpoint rather than invent a parallel one.

---

## I. Google SEO and crawler audit

### I.1 What the reference does well — genuinely

| Finding | Evidence | Why it matters |
|---|---|---|
| **Complete single-page index** | `/travel-guide/`, 434 crawlable links | Every one of 432 archives is 1 click from one URL. Excellent crawl-depth control. |
| **Shallow URLs** | `/{country}/{city}/` | Max depth 2. Cheap to crawl. |
| **Self-referencing canonicals** | Verified on 6 pages | No accidental cross-canonicalisation. |
| **Correct `CollectionPage` + `BreadcrumbList`** | Yoast JSON-LD | Machine-readable hierarchy. |
| **`Sitemap:` directive** | `robots.txt` | Discovery hygiene. |
| **`Allow: /` for all search engines** | `robots.txt` | No accidental crawl blocking. |
| **Real `<a href>` for all navigation** | Verified | No JS-gated content in the index page. |

### I.2 What it does badly — and shouldn't be copied

| Finding | Evidence | Consequence |
|---|---|---|
| **Load-more is the only route to older posts** | `href="#"` + `Loading...`, no pagination links found | Posts beyond #10 on the feed are reachable only via archive pages — and **crawl depth for the feed itself is 1 page**. This is a real discovery constraint. |
| **~359 thin archives** | 1 post per city category, count 0 on parents | Classic thin-archive risk. |
| **All 432 category descriptions empty** | REST `description: ""` | No unique text on any archive. |
| **Auto-templated meta descriptions** | `"{City} cannabis . Our goal is to…"` | Duplicate-modulo-city descriptions, plus a template bug (space before period). |
| **`/` and `/home/` duplicates** | Both 200, both in sitemap | Unnecessary duplicate. |
| **Templated titles, 65 patterns** | Title analysis | Little unique targeting signal. |
| **Promotional link injection in body** | 3 per article to unrelated cities | Looks manipulative; dilutes topical relevance. |
| **Two H1s per post** | `/weed-in-dubai/` | Heading-hierarchy defect. |
| **Non-descriptive image filenames** | `Siberia1.jpg` | Wasted image-SEO surface. |
| **Zero tags** | REST `[]` | No cross-cutting relationship layer at all. |

### I.3 Does Masonry create ranking power? No.

Stated plainly because the brief asked: **the Masonry layout is a visual design choice with no inherent SEO benefit.** Google renders CSS grid and flexbox fine, but a grid confers no ranking advantage over a list. What actually matters on that page is that **every card contains a real crawlable `<a href>`** — which would work identically in a plain `<ul>`. Recreating the aesthetic is a UX decision; it should not be justified in SEO terms.

**Caveat, and it is the important one:** the reference's *load-more* pattern **does** harm discovery, because the card markup beyond page 1 is not in the HTML. Visual choice: neutral. Interaction choice: negative. Do not conflate them.

### I.4 AI / machine-readability (standards only — no invented requirements)

Standards-based improvements, all of which are ordinary good practice with no AI-specific magic and **no promise of indexing, ranking or citation**:

- **Semantic HTML** (`article`, `nav`, `time`, `main`) so structure survives extraction.
- **`CollectionPage` + `BreadcrumbList` + `ItemList`** — as the reference already does correctly.
- **Crawlable internal links, server-rendered** — the one thing that makes a discovery page machine-usable at all.
- **Consistent taxonomy** — a stable vocabulary is more useful than 65 title variants for the same intent.
- **Explicit authorship and `dateModified`** — matters more than usual for safety guidance, where staleness is a correctness problem.
- **Accurate source attribution** on safety claims.

And the boundary, restated: I am **not** recommending that SafewayGuide replicate WeedyGuide's AI-crawler blocks, and **not** suggesting any technique to read content that a publisher has reserved. `ai-train=no` is a rights declaration; the correct engineering response is to respect it.

---

## J. XPATSOFT-SEO integration blueprint

**Feature: XPATSOFT SEO — Editorial Discovery Masonry Engine.** Specification only; not implemented, per the brief.

### J.1 Capability → implementation map

| # | Capability | Implementation | Notes |
|---|---|---|---|
| 1 | Homepage masonry display | `xpatsoft/discovery` block, `mode="feed"` | Server-rendered |
| 2 | Category discovery | `WP_Query` on `category` + `tax_query` | Native |
| 3 | Tag discovery | same, `taxonomy=post_tag` | Native |
| 4 | Keyword relationships | **read-only** view over existing term/post meta | Do not invent a keyword taxonomy; derive from tags + titles |
| 5 | Related articles | extend existing `xpatheme/v1/related/{id}` | Reuse, don't duplicate |
| 6 | Dynamic retrieval | `WP_Query`; REST **only** for load-more | See J.4 |
| 7 | Responsive cards | CSS Grid `auto-fill`/`minmax` | No JS masonry |
| 8 | Category/tag navigation | real archive links in cards | |
| 9 | Configurable filters | block attrs → `tax_query` | |
| 10 | Pagination / load-more | server pager **first**, AJAX enhancement | Non-negotiable |
| 11 | SE-readable HTML links | `<a href>` only | Enforced by a unit test |
| 12 | WP taxonomy integration | `get_the_category()`, `get_the_tags()` | |
| 13 | Customisable cards | template parts, filterable | |
| 14 | Theme-independent | plain PHP renderer + own CSS scope | `.sg-` prefix |
| 15 | Safe with existing themes | no `!important`, no global selectors, scoped enqueue | |

### J.2 Architecture

```
xpatsoft-seo/
├── xpatsoft-seo.php
├── includes/
│   ├── class-sg-discovery-renderer.php   ← owns ALL markup
│   ├── class-sg-discovery-query.php      ← owns ALL WP_Query logic
│   └── class-sg-discovery-rest.php       ← load-more endpoint
├── blocks/discovery/                     ← block.json + render_callback
├── templates/
│   ├── card.php
│   ├── grid.php
│   └── pager.php
└── assets/{css,js}/
```

**Key decision: the renderer is a plain PHP class, not a block and not a shortcode.** The block and the `[sg_discovery]` shortcode are both thin adapters over it. That is what makes it theme-independent and testable, and it means Elementor/WoodMart users and Gutenberg users get byte-identical output.

### J.3 Rendering contract

```php
final class SG_Discovery_Renderer {
    public function render( array $args ): string {
        $args = wp_parse_args( $args, [
            'mode'         => 'feed',      // feed|topics|destinations
            'per_page'     => 12,
            'category'     => '',
            'tag'          => '',
            'show_terms'   => true,
            'show_tags'    => true,
            'show_excerpt' => true,
            'orderby'      => 'date',
            'columns'      => 3,
        ] );

        $query = ( new SG_Discovery_Query() )->build( $args );
        if ( ! $query->have_posts() ) { return ''; }

        $html  = $this->open_grid( $args );
        while ( $query->have_posts() ) {
            $query->the_post();
            $html .= $this->card( $args );      // templates/card.php
        }
        wp_reset_postdata();

        return $html . $this->close_grid() . $this->pager( $query, $args );
    }
}
```

### J.4 REST policy — where it is justified

- **Server-render everything** that matters for discovery.
- **Use REST only** for the load-more append, hitting `wp/v2/posts` or a dedicated `xpatsoft/v1/discovery` route that returns **pre-rendered HTML fragments**, not raw JSON. Returning HTML means the JS does not reimplement the card template — the single most common cause of markup drift between page 1 and page 2.
- **Never** use REST for the initial render. If the first screen requires a fetch, the page is invisible to crawlers that do not execute JS.

### J.5 SEO requirements (enforceable)

1. Every card destination is `<a href>` in server output. **Test:** parse `render()` output, assert ≥1 `<a>` per card.
2. Category labels link to `get_category_link()`; tags to `get_tag_link()`. **Test:** assert no `href="#"` in the grid.
3. No hidden links, no `display:none` link blocks, no keyword-stuffed anchors.
4. Pager emits `rel="prev"`/`rel="next"`.
5. `ItemList` JSON-LD enumerates only **visible** cards.
6. One `<h1>` per page — the renderer emits `<h2>`/`<h3>` only, and documents this.
7. No mass duplicate pages: filtering must use natively-canonical archive URLs, never bespoke query-string permutations.

### J.6 Compatibility

| Environment | Status | Notes |
|---|---|---|
| **Gutenberg** | Full | Registered block with `render_callback` (dynamic — no save/validation issues). |
| **Astra** | Full | Scoped CSS, no `!important`, works with its container widths. |
| **GeneratePress** | Full | Same. |
| **WoodMart** | Good | WoodMart ships its own masonry/blog shortcodes; scope all CSS under `.sg-` and do not touch `.wd-*` classes. Possible FOUC if LiteSpeed CSS-combining is on — register the stylesheet as a separate handle. |
| **Elementor** | Good | Use the shortcode widget. Elementor's CSS-in-file regeneration can purge plugin CSS — enqueue at `wp_enqueue_scripts` with a version, not inline. |
| **Classic themes** | Full | Shortcode path. |
| **LiteSpeed Cache** | Caution | The target runs LiteSpeed. Ensure the load-more REST route is **excluded from page caching** and `wp-json` is not stripped. |
| **The same page twice** | Caution | Two instances on one page must not both claim the same heading ID — generate unique IDs per instance. |

**Documented limitation:** the engine renders a *listing*, not a *layout builder*. It cannot reproduce a theme's bespoke homepage hero or match a theme's exact card styling pixel-for-pixel across all themes — by design, because doing so is what makes such features fragile.

---

## K. Implementation sequence

Ordered by de-risking value, not by enthusiasm.

**Phase 0 — fix the environment (before writing anything)**
1. Decide front page: static page vs posts feed. **Never both** (avoids the `/` + `/home/` duplicate).
2. Set permalinks to `/%postname%/` and lock them. Changing this later invalidates every URL.
3. Install/confirm Yoast (or equivalent) with Pages in the sitemap.
4. Create `/editorial-policy/`, `/about/`, `/privacy-policy/`. Safety guidance without an editorial policy has no credibility.

**Phase 1 — taxonomy skeleton (no content yet)**
5. Create the **8 parent categories only**. Nothing else.
6. Create the 16 tags.
7. Verify: zero empty archives other than the 8 (unavoidable and acceptable while empty), correct slugs, no collisions with existing pages.

**Phase 2 — prove the page template**
8. Add `page-travel-guide.php`, create the `travel-guide` page with `--post_name=travel-guide`.
9. Move CSS/JS out of the HTML into enqueued assets. Verify the page renders with JS disabled.
10. Publish `/travel-guide/` with **region cards in "planned" state** — links present but clearly not-yet-populated. *Do not* ship 75 links to 404s; either omit the destinations or let them point at the parent category until children exist.

**Phase 3 — content, in one vertical slice**
11. Write **3 guides** in one category to validate the model before scaling.
12. Only then create that destination's child category (the ≥3 rule).
13. Confirm the card renders, the category archive is non-thin, and the tag archive has content.

**Phase 4 — the engine**
14. Build `SG_Discovery_Renderer` + `SG_Discovery_Query` as plain PHP.
15. Add the block adapter, then the shortcode adapter.
16. Replace the static cards in `travel-guide.html` with the block call.
17. Add unit tests: `<a>` present, no `href="#"`, pager present, one `<h1>`.

**Phase 5 — scale**
18. Create destination categories only as content reaches 3 guides.
19. Add related-article output via the existing `xpatheme/v1/related` endpoint.
20. Add load-more as enhancement **after** server pagination is proven.

**Do not** import `wordpress-taxonomy-import.xml` into production SafewayGuide. It exists as a structural reference and for a throwaway test install. Its slugs encode another site's subject matter.

---

## L. Evidence and limitations

### L.1 Evidence ledger

| # | Finding | Evidence class |
|---|---|---|
| 1 | WoodMart theme in use | **Near-verified** — REST exposes `cms_block`, `cms_block_cat`, `portfolio`, `project-cat` |
| 2 | Yoast SEO Premium 22.0 / core 28.9 | **Directly observed** — generator string in `yoast_head` |
| 3 | 432 categories: 73 L1 / 359 L2 / depth 2 | **Public API**, pages 1–5, cross-checked against `category-sitemap.xml` |
| 4 | 0 tags | **Public API** `/wp/v2/tags` → `[]`; also no `post_tag` sitemap |
| 5 | 360 posts | **Public API**, 4 pages, all slugs + titles captured |
| 6 | 1 post per city category, 1:1 | **Derived** from API data; max count 1, 0 unmatched |
| 7 | Load-more is JS-only (`href="#"`) | **Directly observed** in served markup |
| 8 | 10 cards initial + `Loading...` | **Directly observed** |
| 9 | Modal `Close` control, theme-wide | **Directly observed** on feed, archive, landing page |
| 10 | `/travel-guide/` = 6 continents → 72 countries → 359 cities, 434 links | **Directly observed**, full page across 5 chunks |
| 11 | 72 vs 73 countries (Singapore anomaly) | **Derived** — sitemap/API vs page content |
| 12 | Slug drift (5 malformed) | **Derived** — post vs category slug comparison |
| 13 | `/` and `/home/` duplicate, both 200 | **Verified through URL testing** |
| 14 | Two H1s on post pages | **Directly observed** on `/weed-in-dubai/` |
| 15 | Descriptions 100% empty | **Public API** |
| 16 | Templated meta descriptions + space-before-period bug | **Directly observed** in `yoast_head` |
| 17 | Promotional in-body city links | **Directly observed**, 3 in the Dubai post |
| 18 | `robots.txt` AI blocks + content signals | **Directly observed** |
| 19 | SafewayGuide is empty (1 post, 1 page, 1 cat) | **Public API** + page fetch |
| 20 | `xpatheme/v1` exists with `/related/{id}`, `/diagnostics` | **Directly observed** in `/wp-json/` |
| 21 | `/travel-guide/` on SafewayGuide = 404 | **Verified through URL testing** |
| 22 | LiteSpeed Cache present | **Directly observed** — `litespeed/v1,v3` namespaces |

### L.2 Explicitly inference, not fact

- All CSS/JS/masonry-library claims in **C.2** — no stylesheet or script was readable.
- Viewport-specific column counts, gaps, typography, hover behaviour.
- The AJAX endpoint used by load-more.
- Mobile rendering of `/travel-guide/`.
- HTTP 200 status for the 426 category/post URLs not individually tested (structurally near-certain; **not** asserted in the CSV).

### L.3 Stated limitations

1. **No raw HTML.** Response-line and header analysis was impossible; everything came through a text extraction layer that drops attributes. This is the single biggest constraint and the reason Part C is split into verified/inferred.
2. **No screenshots.** Chromium's download CDN is unreachable from the sandbox. Screenshots were requested in 2.1 and are not delivered; the page was instead verified structurally (tag balance, anchor resolution, heading order, link inventory) and is previewable live.
3. **"0 tags" may be a REST filtering choice.** It is consistent with the missing `post_tag` sitemap, so I treat it as fact — but if tags are set to non-public, the API would hide them too. To fully rule this out, check a post page's markup for `rel="tag"` links.
4. **Comments not extracted** (out of scope, user-generated).
5. **WeedyGuide's content model is a business model.** Article pages solicit contact by email in comments; several comments are near-identical testimonials. I note this as an observation relevant to *why not to copy the content model*, and make no legal or factual claim about the operators.

### L.4 Source URLs

Primary: `https://weedyguide.com/`, `/home/`, `/travel-guide/`, `/privacy-policy/`, `/robots.txt`, `/sitemap_index.xml`, `/post-sitemap.xml`, `/page-sitemap.xml`, `/category-sitemap.xml`, `/author-sitemap.xml`, `/wp-json/`, `/wp-json/wp/v2/taxonomies`, `/wp-json/wp/v2/categories?per_page=100&page=1…5`, `/wp-json/wp/v2/posts?per_page=100&page=1…4`, `/weed-in-dubai/`, `/weed-in-italy/cannabis-milan/`, `/cannabis-in-singapore/`.

Target: `https://safewayguide.com/`, `/travel-guide/` (404), `/wp-json/`, `/wp-json/wp/v2/pages`, `/wp-json/wp/v2/categories`, `/wp-json/xpatheme/v1/related/1`.

---

## Appendix — deliverable manifest

| File | Type | Contents |
|---|---|---|
| `RESEARCH-REPORT.md` | Markdown | This report |
| `travel-guide.html` | HTML | Standalone SafewayGuide Travel Guide page (≈69 KB) |
| `categories.csv` | CSV | 432 categories, full hierarchy |
| `tags.csv` | CSV | Header only — 0 tags (correct) |
| `keywords.csv` | CSV | 221 keyword records with provenance |
| `taxonomy_relationships.csv` | CSV | 360 category→article relationships |
| `content_url_inventory.csv` | CSV | 797 URLs with type/title/status |
| `wordpress-taxonomy-import.xml` | WXR 1.2 | 432 category terms, hierarchy only |

All generated from live data during this investigation, validated as described in E.1, and committed to branch `arena/41f326ac-xpatsoft-tools`.
