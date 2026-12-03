#!/usr/bin/env python3
"""Stage 7 - render tour-guide-corrected.html from the validated model.

Self-contained: data embedded as JSON, vanilla JS, no external assets.
"""
import html
import json
import os
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DELIV = os.path.join(os.path.dirname(BASE), "deliverables")
m = json.load(open(os.path.join(BASE, "model.json")))
master = json.load(open(os.path.join(DELIV, "traveltourcare-master-data.json")))

E = html.escape
listed = m["listed"]
countries = {c["slug"]: c for c in m["countries"] if c["status"] == "listed"}
regions = m["regions"]
continents = m["continents"]
pages = m["pages"]
totals = master["totals"]
posts = master["posts"]
cat_by_id = {c["id"]: c for c in master["categories"]}

# Root-level duplicate city terms whose children really belong to a country
REPARENT = {"tokyo-2": "japan", "chongqing-2": "china", "guangzhou-2": "china",
            "kadoma-2": "zimbabwe", "south-korea-2": "south-korea"}
MISFILED = {}  # term_id -> note shown in the directory
for d in listed:
    if d["level"] == "city" and d["parent_slug"] in REPARENT:
        d["display_country"] = REPARENT[d["parent_slug"]]
        MISFILED[d["term_id"]] = f"term is a root-level duplicate of {d['parent_slug'][:-2]}; shown under {countries[REPARENT[d['parent_slug']]]['name']}"
    elif d["level"] == "city":
        d["display_country"] = d["country_slug"]
    else:
        d["display_country"] = d["slug"]
for tid, note in {15343: "Caribbean country filed as a child of Spain; archive resolves to /spain/trinidad-and-tobago/",
                  15285: "city duplicate filed under the root term /trinidad/ (archive /trinidad/trinidad-trinidad/)"}.items():
    MISFILED[tid] = note

# group cities by display country
cities_of = defaultdict(list)
for d in listed:
    if d["level"] == "city":
        cities_of[d["display_country"]].append(d)
for v in cities_of.values():
    v.sort(key=lambda d: d["name"].lower())

# ---- corrections list (what differs from the live /tour-guide/ page) -------
cities = [d for d in listed if d["level"] == "city"]
LIVE = json.load(open(os.path.join(BASE, "raw", "tour_guide_live_listing.json")))
live = LIVE["live_listing"]
by_name = {c["name"]: c for c in countries.values()}
city_count = Counter(d["country_slug"] for d in cities)
omitted_lists = sorted(((n, city_count[by_name[n]["slug"]]) for n, l in live.items()
                        if n in by_name and l["destinations"] == 0 and city_count.get(by_name[n]["slug"])), key=lambda x: -x[1])
absent = [c for c in countries.values() if c["name"] not in live]
live_under = sorted(((n, l["articles"], by_name[n]["observed_post_count"]) for n, l in live.items()
                     if n in by_name and l["articles"] != by_name[n]["observed_post_count"]), key=lambda x: x[2] - x[1], reverse=True)

corrections = [
    ("Destination archive count", "Live page: 1,107 destination archives.",
     f"This edition: {totals['destinations_listed']:,} archives with at least one published article "
     f"({totals['country_destinations']} country + {totals['city_destinations']:,} city). Like-for-like on city archives the live page is {totals['city_destinations'] - 1107} short: "
     f"it prints no destination list for {len(omitted_lists)} countries that do have city archives ({sum(n for _, n in omitted_lists)} archives), omits Georgia entirely, "
     f"lists Papua New Guinea with 0 articles and the empty term Kalmunai, and misses individual items elsewhere."),
    ("Country count", "Live page: 151 country guides.", "Confirmed: 151 country-level terms with >=1 published article (155 real country terms in total, 4 empty). Georgia is listed here; Papua New Guinea (0 articles) is not."),
    ("Region model", "24 regions, 6 continents.", "Confirmed: identical 24-region model; every one of the 163 root geographic terms is assigned. Cyprus is placed in Western Asia (UN M49) rather than Southern Europe."),
    ("Article counts per country", "Prints WordPress's term count (posts assigned directly to the country term).",
     f"Counts posts in the country term AND its city terms, i.e. what the archive page lists. Differs for {len(live_under)} countries: "
     + ", ".join(f"{n} {a}->{b}" for n, a, b in live_under) + ". Cause: posts that carry only a city term."),
    ("Duplicate country / city terms", "Not disclosed.",
     "Root terms bosnia (6 city children; used as the Bosnia and Herzegovina archive), korea and south-korea-2 (duplicate spellings of South Korea) are merged into their country; tokyo-2, chongqing-2, guangzhou-2, kadoma-2 are root-level copies of city terms and are merged into the canonical city (post 3880 is counted under Japan > Tokyo). Their own archives are listed in url-audit.csv as alias/excluded archives."),
    ("Misfiled terms", "Not disclosed.", "Trinidad and Tobago (15343) is a child of Spain and resolves to /spain/trinidad-and-tobago/ (shown under Spain, flagged); trinidad-trinidad (15285) resolves to /trinidad/trinidad-trinidad/; Atlanta, Augusta, Columbus and Savannah are US-state cities filed under the country term georgia (listed under Georgia as the taxonomy dictates, but a defect)."),
    ("Unfiled articles", "Not shown.", f"{totals['posts_without_destination']} published articles belong to no country or city archive (legacy cannabis-topic categories, subject hubs, or Uncategorized). Listed in a dedicated section so every article stays reachable."),
    ("Duplicate articles per destination", "Not disclosed.", f"{totals['city_terms_with_duplicate_posts']} city terms carry more than one article (e.g. Tuy Hoa x4, Joensuu x3, Beijing x7). Article counts are shown next to each destination."),
    ("Stale term counters", "Trusts WordPress counts.", "Kalmunai (count 1, 0 posts) is listed by the live page as a destination although its archive is empty; Ratnapura (count 1, 2 posts) and Fethiye (count 2, 1 post) are mis-counted. This edition derives counts from the posts."),
    ("Empty terms", "Omitted.", f"Omitted here as well ({sum(1 for c in m['countries'] if c['status']=='excluded_empty')} empty country terms, {sum(1 for d in master['destinations'] if d['status']!='listed' and d['level']=='city')} empty city terms), listed in content-gaps.csv with a recommendation."),
    ("Search & filter", "Client-side search and region filter.", "Re-implemented with accessible markup (labelled inputs, aria-live result count, keyboard-operable disclosure elements), no build step, no external scripts."),
]

# ---------------------------------------------------------------- data model
data = {
    "stats": {
        "continents": len(continents), "regions": len(regions),
        "countries": totals["country_destinations"], "archives": totals["destinations_listed"],
        "city_archives": totals["city_destinations"], "articles": totals["posts"],
    },
    "continents": [],
    "hubs": [],
    "unfiled": [],
}
for cnt in continents:
    c_rec = {"name": cnt["continent"], "regions": []}
    for r in [x for x in regions if x["continent"] == cnt["continent"]]:
        r_rec = {"name": r["region"], "countries": []}
        for slug, c in sorted(countries.items(), key=lambda kv: kv[1]["name"].lower()):
            if c["region"] != r["region"]:
                continue
            cities = [{"name": d["name"], "url": d["archive_url"], "articles": d["observed_post_count"],
                       "flag": MISFILED.get(d["term_id"], "")} for d in cities_of.get(slug, [])]
            r_rec["countries"].append({
                "name": c["name"], "slug": slug, "url": c["archive_url"],
                "alias_urls": c.get("alias_archive_urls", []),
                "articles": c["observed_post_count"], "cities": cities,
            })
        c_rec["regions"].append(r_rec)
    data["continents"].append(c_rec)

for p in pages:
    if p["id"] in (12351, 12359, 12360, 12361, 12389, 12429, 12443, 12461, 12471, 12472, 12473, 12474, 24050):
        data["hubs"].append({"title": p["title"], "url": p["link"]})
data["hubs"].sort(key=lambda h: h["title"])

geo_ids = {d["term_id"] for d in listed}
for p in posts:
    if not p["countries"]:
        data["unfiled"].append({"id": p["id"], "title": p["title"] or p["slug"], "url": p["link"],
                                "date": p["date"][:10], "categories": "; ".join(cat_by_id[c]["name"] for c in p["categories"])})
data["unfiled"].sort(key=lambda u: (u["categories"], u["title"]))

json_blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tour Guide (corrected edition) - TravelTourCare destination directory</title>
<meta name="description" content="A single, crawlable index to every country and destination archive published on TravelTourCare, organised by continent, region and country, and linked only to pages that exist. Corrected edition: {totals['destinations_listed']:,} archives, {totals['posts']:,} articles.">
<meta name="robots" content="index,follow">
<style>
:root{{--ink:#1c2430;--muted:#5b6673;--line:#dfe4ea;--bg:#f7f8fa;--card:#fff;--accent:#1f6f5f;--accent-2:#c9811a}}
*{{box-sizing:border-box}}
body{{margin:0;font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink);background:var(--bg)}}
a{{color:var(--accent)}}
header{{background:linear-gradient(135deg,#143f37,#1f6f5f);color:#fff;padding:2.2rem 1rem 1.6rem}}
header .wrap{{max-width:1100px;margin:0 auto}}
header h1{{margin:0 0 .4rem;font-size:1.9rem;line-height:1.2}}
header p{{margin:.2rem 0;opacity:.92}}
.stats{{display:flex;flex-wrap:wrap;gap:.6rem;margin:1.1rem 0 .4rem}}
.stats span{{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.25);border-radius:999px;padding:.3rem .8rem;font-size:.92rem}}
nav.toc{{max-width:1100px;margin:1rem auto 0;display:flex;flex-wrap:wrap;gap:.5rem}}
nav.toc a{{color:#fff;text-decoration:none;border:1px solid rgba(255,255,255,.4);border-radius:6px;padding:.25rem .65rem;font-size:.9rem}}
nav.toc a:hover,nav.toc a:focus{{background:rgba(255,255,255,.15)}}
main{{max-width:1100px;margin:0 auto;padding:1.2rem 1rem 3rem}}
section{{margin:2rem 0}}
h2{{font-size:1.35rem;margin:0 0 .6rem;padding-bottom:.35rem;border-bottom:2px solid var(--line)}}
h3{{font-size:1.1rem;margin:1.4rem 0 .5rem}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:.7rem}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:.9rem 1rem;text-decoration:none;color:var(--ink)}}
.card:hover,.card:focus{{border-color:var(--accent);box-shadow:0 2px 8px rgba(0,0,0,.06)}}
.card b{{display:block;font-size:1.05rem}}
.card small{{color:var(--muted)}}
.controls{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:1rem;display:grid;gap:.7rem}}
.controls .row{{display:flex;flex-wrap:wrap;gap:.6rem;align-items:flex-end}}
.controls label{{display:flex;flex-direction:column;font-size:.82rem;color:var(--muted);gap:.25rem}}
.controls input,.controls select{{font:inherit;padding:.5rem .6rem;border:1px solid #c7cfd8;border-radius:6px;min-width:220px}}
.controls button{{font:inherit;padding:.5rem .8rem;border:1px solid #c7cfd8;border-radius:6px;background:#fff;cursor:pointer}}
.controls button:hover,.controls button:focus{{border-color:var(--accent)}}
#count{{font-size:.92rem;color:var(--muted);margin:0}}
#empty{{display:none;background:#fff6e5;border:1px solid #f0cf8a;border-radius:8px;padding:.8rem 1rem}}
details.continent{{background:var(--card);border:1px solid var(--line);border-radius:10px;margin:.8rem 0}}
details.continent>summary{{cursor:pointer;padding:.9rem 1rem;font-weight:600;font-size:1.12rem;list-style:none;display:flex;justify-content:space-between;gap:1rem;align-items:baseline}}
details.continent>summary::-webkit-details-marker{{display:none}}
details.continent>summary small{{font-weight:400;color:var(--muted)}}
details.continent>.body{{padding:0 1rem 1rem}}
.region{{margin:1.1rem 0 .4rem;font-size:1rem;color:var(--accent);text-transform:uppercase;letter-spacing:.04em}}
.country{{margin:.55rem 0;padding:.6rem .8rem;border:1px solid var(--line);border-radius:8px;background:#fff}}
.country h4{{margin:0 0 .25rem;font-size:1rem}}
.country h4 a{{text-decoration:none;font-weight:600}}
.country h4 a:hover{{text-decoration:underline}}
.country .meta{{font-size:.85rem;color:var(--muted);margin:0 0 .35rem}}
.country ul{{margin:0;padding-left:1.2rem;columns:2;column-gap:2rem}}
.country ul.multi{{columns:3}}
.country li{{break-inside:avoid;font-size:.93rem;padding:.05rem 0}}
.country li .n{{color:var(--muted);font-size:.82rem}}
.flag{{display:inline-block;margin-left:.3rem;font-size:.72rem;color:#8a5a00;background:#fff3d6;border:1px solid #f0cf8a;border-radius:4px;padding:0 .3rem;cursor:help}}
.hubs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:.6rem}}
.hubs a{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.7rem .9rem;text-decoration:none}}
.hubs a:hover,.hubs a:focus{{border-color:var(--accent)}}
ol.steps{{padding-left:1.4rem}}
table{{border-collapse:collapse;width:100%;background:var(--card);font-size:.92rem}}
th,td{{border:1px solid var(--line);padding:.5rem .6rem;text-align:left;vertical-align:top}}
th{{background:#eef2f5}}
.unfiled ul{{columns:2;column-gap:2rem;padding-left:1.2rem;margin:0}}
.unfiled li{{break-inside:avoid;font-size:.9rem;margin:.15rem 0}}
.unfiled li small{{color:var(--muted)}}
.note{{background:#eef6f3;border-left:4px solid var(--accent);padding:.7rem 1rem;border-radius:6px;font-size:.93rem}}
footer{{max-width:1100px;margin:0 auto;padding:1rem;color:var(--muted);font-size:.85rem;border-top:1px solid var(--line)}}
@media (max-width:700px){{.country ul,.country ul.multi{{columns:1}}.unfiled ul{{columns:1}}}}
@media print{{.controls,nav.toc{{display:none}}details.continent{{break-inside:avoid}}}}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <h1>Explore the World. Understand Every Destination.</h1>
    <p>A single, crawlable index to every country and destination archive published on TravelTourCare, organised by continent, region and country, and linked only to pages that exist.</p>
    <p><strong>Corrected edition</strong> &mdash; rebuilt from the public WordPress REST API on 2 December 2026; every count below is reconciled against the live taxonomy.</p>
    <div class="stats" id="stats"></div>
  </div>
  <nav class="toc" aria-label="On this page">
    <a href="#continents">Continents</a><a href="#find">Find a destination</a><a href="#hubs">Subject hubs</a><a href="#directory">Full directory</a><a href="#unfiled">Unfiled articles</a><a href="#corrections">Corrections</a><a href="#method">Method</a>
  </nav>
</header>
<main>

<section id="continents" aria-labelledby="h-continents">
  <h2 id="h-continents">Start with a continent</h2>
  <p>Six continents are represented in the destination archive; Antarctica is not, and is therefore not listed rather than shown as an empty shell.</p>
  <div class="cards" id="continent-cards"></div>
</section>

<section id="find" aria-labelledby="h-find">
  <h2 id="h-find">Find a destination</h2>
  <div class="controls">
    <div class="row">
      <label>Search country, region, continent or city
        <input id="q" type="search" placeholder="e.g. japan, lusaka, Western Europe" autocomplete="off"></label>
      <label>Region
        <select id="region"><option value="">All regions</option></select></label>
      <label>Continent
        <select id="continent"><option value="">All continents</option></select></label>
      <button type="button" id="expand">Expand all</button>
      <button type="button" id="collapse">Collapse all</button>
      <button type="button" id="clear">Clear</button>
    </div>
    <p id="count" aria-live="polite"></p>
  </div>
  <div id="empty" role="status"><strong>No destination matches that search.</strong> Try a shorter fragment of the name, choose a different region, or use Clear to restore the full directory.</div>
</section>

<section id="hubs" aria-labelledby="h-hubs">
  <h2 id="h-hubs">Understand before you arrive (subject hubs)</h2>
  <div class="hubs" id="hub-list"></div>
  <h3>How to research a trip (6 steps)</h3>
  <ol class="steps">
    <li>Decide the season first</li><li>Then the region</li><li>Then the transport spine</li><li>Check entry and health</li><li>Read the local rules</li><li>Then book, and stay flexible</li>
  </ol>
</section>

<section id="directory" aria-labelledby="h-dir">
  <h2 id="h-dir">The full directory</h2>
  <p>Continent, then region, then country, then destination &mdash; each alphabetical within its group. Every destination shown has at least one published article; empty taxonomy terms are omitted rather than linked. Figures show article counts; a <span class="flag" aria-hidden="true">flag</span> marks a term whose archive lives under a misfiled parent (hover or focus for detail).</p>
  <div id="dir"></div>
</section>

<section id="unfiled" class="unfiled" aria-labelledby="h-unfiled">
  <h2 id="h-unfiled">Articles without a destination archive</h2>
  <p>These published articles are filed only under legacy cannabis-topic categories, subject hubs or Uncategorized, so they belong to no country or city archive. They are listed here so that every published article remains reachable from the directory.</p>
  <ul id="unfiled-list"></ul>
</section>

<section id="corrections" aria-labelledby="h-corr">
  <h2 id="h-corr">Corrections applied in this edition</h2>
  <table>
    <thead><tr><th scope="col">Item</th><th scope="col">Live /tour-guide/ page</th><th scope="col">This edition</th></tr></thead>
    <tbody>
{"".join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td></tr>' for a, b, c in corrections)}
    </tbody>
  </table>
</section>

<section id="method" aria-labelledby="h-method">
  <h2 id="h-method">Method and provenance</h2>
  <div class="note">
    <p><strong>Source.</strong> Public WordPress REST API (<code>wp/v2/posts</code>, <code>pages</code>, <code>categories</code>, <code>tags</code>, <code>types</code>, <code>taxonomies</code>) and <code>sitemap_index.xml</code> on traveltourcare.com, read-only, on 2 December 2026. No login, no content modified.</p>
    <p><strong>Completeness check.</strong> {totals['posts']:,} published posts were retrieved (16 pages: 15 x 100 + 38) and reconciled against the taxonomy: all 163 country-level terms' WordPress counts equal the number of distinct posts resolved to them, which is only possible if the post set is complete.</p>
    <p><strong>Archive URLs</strong> follow the site's permalink structure exactly (no <code>/category/</code> base; <code>/{{country}}/</code> and <code>/{{country}}/{{city}}/</code>), taken from the REST <code>link</code> field where present and derived otherwise. They were not individually HTTP-checked; see url-audit.csv.</p>
    <p><strong>Companion files.</strong> traveltourcare-master-data.json (full dataset), 12 CSV exports, report.md, qa-report.md.</p>
  </div>
</section>
</main>
<footer>Generated 2026-12-02 from the TravelTourCare public REST API. Figures are point-in-time; the site is updated daily.</footer>

<script type="application/json" id="data">{json_blob}</script>
<script>
(function(){{
  const D = JSON.parse(document.getElementById('data').textContent);
  const $ = id => document.getElementById(id);
  const S = D.stats;
  $('stats').innerHTML = ['<span>'+S.continents+' continents</span>','<span>'+S.regions+' regions</span>',
    '<span>'+S.countries+' country guides</span>','<span>'+S.archives.toLocaleString()+' destination archives ('+S.city_archives.toLocaleString()+' cities)</span>',
    '<span>'+S.articles.toLocaleString()+' articles</span>'].join('');
  // continent cards
  $('continent-cards').innerHTML = D.continents.map(c=>{{
    const countries=c.regions.reduce((n,r)=>n+r.countries.length,0);
    const dest=c.regions.reduce((n,r)=>n+r.countries.reduce((k,x)=>k+1+x.cities.length,0),0);
    return '<a class="card" href="#c-'+c.name.toLowerCase().split(' ').join('-')+'"><b>'+esc(c.name)+'</b><small>'+countries+' countries &middot; '+dest+' destinations</small></a>';
  }}).join('');
  // hubs
  $('hub-list').innerHTML = D.hubs.map(h=>'<a href="'+esc(h.url)+'">'+esc(h.title)+'</a>').join('');
  // unfiled
  $('unfiled-list').innerHTML = D.unfiled.map(u=>'<li><a href="'+esc(u.url)+'">'+esc(u.title)+'</a> <small>('+esc(u.date)+') &middot; '+esc(u.categories)+'</small></li>').join('');
  // selects
  const regions=[...new Set(D.continents.flatMap(c=>c.regions.map(r=>r.name)))].sort();
  $('region').innerHTML='<option value="">All regions</option>'+regions.map(r=>'<option>'+esc(r)+'</option>').join('');
  $('continent').innerHTML='<option value="">All continents</option>'+D.continents.map(c=>'<option>'+esc(c.name)+'</option>').join('');
  // directory
  const dir=$('dir'); let html='';
  D.continents.forEach(c=>{{
    const countries=c.regions.reduce((n,r)=>n+r.countries.length,0);
    const dest=c.regions.reduce((n,r)=>n+r.countries.reduce((k,x)=>k+1+x.cities.length,0),0);
    const id='c-'+c.name.toLowerCase().split(' ').join('-');
    html+='<details class="continent" open id="'+id+'"><summary>'+esc(c.name)+' <small>'+countries+' countries &middot; '+dest+' destinations</small></summary><div class="body">';
    c.regions.forEach(r=>{{
      html+='<h3 class="region" data-region="'+esc(r.name)+'">'+esc(r.name)+'</h3>';
      r.countries.forEach(x=>{{
        const cls=x.cities.length>=12?'multi':'';
        const alias=x.alias_urls.length?' <small>(also <a href="'+esc(x.alias_urls[0])+'">'+esc(x.alias_urls[0].replace('https://traveltourcare.com',''))+'</a>)</small>':'';
        html+='<div class="country" data-country="'+esc(x.name)+'" data-region="'+esc(r.name)+'" data-continent="'+esc(c.name)+'" data-text="'+esc((x.name+' '+r.name+' '+c.name+' '+x.cities.map(k=>k.name).join(' ')).toLowerCase())+'">';
        html+='<h4><a href="'+esc(x.url)+'">'+esc(x.name)+'</a></h4><p class="meta">'+x.articles+' article'+(x.articles===1?'':'s')+alias+'</p>';
        if(x.cities.length){{html+='<ul class="'+cls+'">'+x.cities.map(k=>'<li><a href="'+esc(k.url)+'">'+esc(k.name)+'</a>'+(k.articles>1?' <span class="n">('+k.articles+' articles)</span>':'')+(k.flag?' <span class="flag" tabindex="0" title="'+esc(k.flag)+'" aria-label="Note: '+esc(k.flag)+'">flag</span>':'')+'</li>').join('')+'</ul>';}}
        else{{html+='<p class="meta">No destination archives yet &mdash; country guide only.</p>';}}
        html+='</div>';
      }});
    }});
    html+='</div></details>';
  }});
  dir.innerHTML=html;
  function esc(s){{return String(s).replace(/[&<>"]/g,ch=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[ch]));}}
  // filtering
  const cards=[...dir.querySelectorAll('.country')];
  function apply(){{
    const q=$('q').value.trim().toLowerCase(), rg=$('region').value, ct=$('continent').value;
    let shown=0, shownCities=0;
    cards.forEach(el=>{{
      const ok=(!q||el.dataset.text.includes(q))&&(!rg||el.dataset.region===rg)&&(!ct||el.dataset.continent===ct);
      el.hidden=!ok; if(ok){{shown++; shownCities+=el.querySelectorAll('li').length+1;}}
    }});
    dir.querySelectorAll('details.continent').forEach(d=>{{d.hidden=![...d.querySelectorAll('.country')].some(c=>!c.hidden);}});
    dir.querySelectorAll('.region').forEach(h=>{{
      let n=h.nextElementSibling, any=false; while(n&&!n.classList.contains('region')&&n.tagName!=='DETAILS'){{if(n.classList.contains('country')&&!n.hidden)any=true; n=n.nextElementSibling;}} h.hidden=!any;
    }});
    const dests=shownCities-shown; const filtered=!!(q||rg||ct);
    $('count').textContent='Showing '+shown+' of '+S.countries+' country guides · '+dests.toLocaleString('en-US')+' destination '+(dests===1?'archive':'archives')+(filtered?' (filtered)':'');
    $('empty').style.display=shown?'none':'block';
  }}
  ['q','region','continent'].forEach(id=>$(id).addEventListener('input',apply));
  ['q','region','continent'].forEach(id=>$(id).addEventListener('change',apply));
  $('expand').onclick=()=>dir.querySelectorAll('details.continent').forEach(d=>d.open=true);
  $('collapse').onclick=()=>dir.querySelectorAll('details.continent').forEach(d=>d.open=false);
  $('clear').onclick=()=>{{$('q').value='';$('region').value='';$('continent').value='';apply();$('q').focus();}};
  apply();
}})();
</script>
</body>
</html>
"""

out = os.path.join(DELIV, "tour-guide-corrected.html")
open(out, "w", encoding="utf-8").write(HTML)
print("wrote", out, len(HTML), "bytes")
print("countries:", sum(len(r["countries"]) for c in data["continents"] for r in c["regions"]),
      "cities:", sum(len(x["cities"]) for c in data["continents"] for r in c["regions"] for x in r["countries"]))
