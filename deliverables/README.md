# TravelTourCare — site data extraction & destination-directory package

**Site:** https://traveltourcare.com · **Extraction date:** 2 December 2026 · **Method:** public WordPress REST API + `sitemap_index.xml`, read-only

A complete, reconciled snapshot of the site's content model (1,538 posts, 18 pages, 1,541 categories, 24 regions / 6 continents / 151 country guides / 1,349 destination archives), the relationships between them, an audited URL list, a keyword catalogue, a prioritised list of content gaps, and a corrected, self-contained rebuild of the `/tour-guide/` directory page.

## What is in the package

| File | What it is |
|---|---|
| `report.md` | **Start here.** Findings, method, reconciliation against the live `/tour-guide/` page, taxonomy defects, SEO findings, prioritised actions, limitations |
| `tour-guide-corrected.html` | Corrected destination directory — open in any browser; single file, no build step, no external assets (search, region/continent filter, collapsible continents, unfiled-article list, corrections table) |
| `traveltourcare-master-data.json` | Full validated dataset: site metadata, totals, sitemaps, posts, pages, categories, tags, taxonomies, geo entities, countries, regions, continents, destinations, keywords, internal links, URL audit, exceptions |
| `categories.csv` | 1,541 category terms: kind (country / city / legacy topic / hub / non-country root / uncategorized), parent, WordPress count, observed post count, archive URL, listed flag |
| `tags.csv` | 397 captured tags (**partial** — see Limitations) with pattern classification |
| `taxonomies.csv` | `category` and `post_tag` definitions from `wp/v2/taxonomies` |
| `posts.csv` | 1,538 posts: date, link, slug, title (where captured), category ids/names, resolved country/city ids and names, `country_inferred` flag, path depth |
| `pages.csv` | All 18 pages |
| `sitemap-urls.csv` | 2,924 URLs by sitemap: the 19 child sitemaps, every page, every post, every listed destination archive |
| `geographical-entities.csv` | Country and city entities with continent, region, parent, article counts, archive URL, listed flag |
| `country-destinations.csv` | One row per country group (160 = 163 root terms with 3 alias roots merged), including exclusions with reasons (empty countries, Sardinia, duplicate city roots) |
| `keywords.csv` | 4,943 keywords in five types: **A** stored SEO metadata (Yoast samples), **B** post-slug tokens/bigrams, **C** taxonomy terms, **D** geographic entities, **E** suggested/gap-derived; with source and weight |
| `internal-links.csv` | 2,989 post → country-archive / city-archive / hub-page relationships with provenance |
| `url-audit.csv` | 1,428 URLs with type, term id, method and verification status (derived from permalinks; **not** HTTP-checked): 1,349 listed archives, 59 excluded archives (empty / non-country / duplicate roots), 2 alias archives, 18 pages |
| `content-gaps.csv` | 161 gaps: empty terms, unfiled posts, countries without destinations, missing meta descriptions / Open Graph, stale term counters — each with evidence and a recommendation |
| `qa-report.md` | Results of the automated QA run over every file in this package |
| `pipeline/` | The extraction scripts (incl. the jsdom functional test), raw REST captures, merged intermediates and `model.json` needed to regenerate everything |
| `MANIFEST.md` | Byte sizes and SHA-256 of every file in the ZIP |
| `traveltourcare-deliverables.zip` | Everything above in one archive |

## Key facts

- WordPress + Astra + Elementor + Yoast SEO Premium. Permalinks have no `/category/` base: `/{country}/`, `/{country}/{city}/`, posts `/{country}/{slug}/`.
- Category `count` in WordPress = posts assigned **directly** to a term (verified on 1,408 of 1,411 geographic terms; Kalmunai, Fethiye and Ratnapura have stale counters). `observed_post_count` = posts in the term or any child term, i.e. what the archive page lists.
- 41 published articles belong to no destination archive; 134 city archives hold 2–8 near-duplicate articles; 8 duplicate/non-country root terms and 3 misfiled terms are documented in `report.md` §7.
- The live `/tour-guide/` page reports 1,107 destination archives; 1,198 city archives (+151 country archives) have published articles. The difference is fully accounted for in `report.md` §5.1.

## Limitations

- Tags are **partial** (397 of ≈13.7k). Tag archives are not in the directory.
- URLs are derived from the taxonomy permalink pattern, not individually HTTP-checked.
- Yoast head data was sampled on 5 documents; per-post focus keyphrases are not exposed by the public REST API.
- No Search Console, analytics or ranking data was used; no volume/impression/position figures appear anywhere.
- Region placement follows the live page's UN M49-style model (Cyprus → Western Asia, Russia → Eastern Europe, Türkiye → Western Asia, Kosovo → Eastern Europe).

## Regenerating

```
python3 extraction/scripts/01_merge.py      # raw REST captures -> extraction/merged/*.json
python3 extraction/scripts/02_taxonomy.py    # relationship mapping + reconciliation (console)
python3 extraction/scripts/03_build.py       # master JSON, 12 CSVs, extraction/model.json
python3 extraction/scripts/04_tourguide.py   # tour-guide-corrected.html
python3 extraction/scripts/05_report.py      # report.md
python3 extraction/scripts/06_qa.py          # qa-report.md (exit code 0 = all checks pass)
```

`06_qa.py` runs the HTML functional test (`html_functional_test.js`) when `node` and a `jsdom` install are available.
