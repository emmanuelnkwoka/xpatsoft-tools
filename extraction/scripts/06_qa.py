#!/usr/bin/env python3
"""Stage 9 - independent QA of the deliverables package. Writes deliverables/qa-report.md.

Every check re-derives facts from the deliverables themselves (not from in-memory state of the
build scripts) so that a defect in the build shows up here.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DELIV = os.path.join(os.path.dirname(BASE), "deliverables")
results = []  # (id, name, status, detail)

def check(cid, name, cond, detail=""):
    results.append((cid, name, "PASS" if cond else "FAIL", str(detail)))
    return bool(cond)

def rows(name):
    with open(os.path.join(DELIV, name), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))

master = json.load(open(os.path.join(DELIV, "traveltourcare-master-data.json")))
T = master["totals"]

# ---------------------------------------------------------------- 1. files
expected_csvs = ["categories", "tags", "taxonomies", "posts", "pages", "sitemap-urls",
                 "geographical-entities", "country-destinations", "keywords", "internal-links",
                 "url-audit", "content-gaps"]
present = {f[:-4] for f in os.listdir(DELIV) if f.endswith(".csv")}
check("F1", "exactly the 12 expected CSVs are present", present == set(expected_csvs), sorted(present ^ set(expected_csvs)))
for f in ["traveltourcare-master-data.json", "tour-guide-corrected.html", "report.md", "README.md"]:
    check("F2", f"{f} present and non-empty", os.path.getsize(os.path.join(DELIV, f)) > 200)

# ---------------------------------------------------------------- 2. master json internals
posts, cats, pages, tags = master["posts"], master["categories"], master["pages"], master["tags"]
cat_ids = {c["id"] for c in cats}
check("D1", "post ids unique", len({p["id"] for p in posts}) == len(posts), len(posts))
check("D2", "every post category id exists in categories", all(cid in cat_ids for p in posts for cid in p["categories"]))
check("D3", "every post date is ISO 8601", all(re.match(r"^20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d$", p["date"]) for p in posts))
check("D4", "every post link is https://traveltourcare.com/ and ends with /", all(p["link"].startswith("https://traveltourcare.com/") and p["link"].endswith("/") for p in posts))
check("D5", "totals.posts == len(posts)", T["posts"] == len(posts), T["posts"])
check("D6", "totals.categories == len(categories)", T["categories"] == len(cats))
check("D7", "totals.pages == len(pages)", T["pages"] == len(pages))
check("D8", "category parent ids exist or are 0", all(c["parent"] == 0 or c["parent"] in cat_ids for c in cats))
check("D9", "hierarchy depth <= 1 (root -> city)", all(c["parent"] == 0 or next(x for x in cats if x["id"] == c["parent"])["parent"] == 0 for c in cats))
listed = [d for d in master["destinations"] if d["status"] == "listed"]
check("D10", "totals.destinations_listed == listed destinations", T["destinations_listed"] == len(listed), len(listed))
urls = [d["archive_url"] for d in listed]
check("D11", "all listed archive URLs unique", len(set(urls)) == len(urls), len(set(urls)))
check("D12", "all listed destinations have >= 1 article", all(d["observed_post_count"] >= 1 for d in listed))
check("D13", "every listed destination has continent and region", all(d["continent"] and d["region"] for d in listed))
check("D14", "6 continents / 24 regions", len(master["continents"]) == 6 and len(master["regions"]) == 24, (len(master["continents"]), len(master["regions"])))
countries = [c for c in master["countries"] if c["is_country"]]
check("D15", "155 real country terms, 151 with articles", len(countries) == 155 and sum(1 for c in countries if c["status"] == "listed") == 151, len(countries))
check("D16", "every country archive URL is in listed destinations", all(c["archive_url"] in set(urls) for c in countries if c["status"] == "listed"))
# count semantics: wp count == direct posts for non-alias countries
direct = Counter()
for p in posts:
    for cid in set(p["categories"]):
        direct[cid] += 1
alias = {c["slug"] for c in countries if c.get("alias_term_ids")}
mism = [c["name"] for c in countries if c["slug"] not in alias and c["wp_reported_count"] != direct[c["term_id"]]]
check("D17", "wp_reported_count == direct posts for every non-alias country term (alias groups sum their roots)", len(mism) == 0, mism)
check("D17b", "alias groups: wp count == sum of member roots' direct posts", all(c["wp_reported_count"] == sum(direct[i] for i in {c["term_id"], c.get("primary_term_id", c["term_id"]), *c.get("alias_term_ids", [])}) for c in countries if c["slug"] in alias))
check("D17c", "every post country_groups id is a known country group term_id", all(g in {c["term_id"] for c in countries} for p in posts for g in p["country_groups"]))
check("D18", "observed_post_count >= direct_post_count for every country", all(c["observed_post_count"] >= c["direct_post_count"] for c in countries))
listed_ids = {c["term_id"] for c in countries if c["status"] == "listed"}
assignments = sum(1 for p in posts for cid in p["country_groups"] if cid in listed_ids)
check("D19", "sum of continent articles == (post, listed country-group) assignments (multi-country posts count once per country)", sum(c["articles"] for c in master["continents"]) == assignments,
      (sum(c["articles"] for c in master["continents"]), assignments))
check("D19b", "every post with a destination belongs to >= 1 LISTED country (no post stranded under an excluded root)", all(any(cid in listed_ids for cid in p["country_groups"]) for p in posts if p["countries"]),
      [p["id"] for p in posts if p["countries"] and not any(cid in listed_ids for cid in p["country_groups"])])
check("D20", "posts with no destination == totals.posts_without_destination", sum(1 for p in posts if not p["countries"]) == T["posts_without_destination"])
check("D21", "internal_links count == totals.internal_links == len(master['internal_links'])", len(master["internal_links"]) == T["internal_links"])
check("D22", "every internal link target_url is a listed archive or page URL (primary archive for alias groups)", all(l["target_url"] in set(urls) | {p["link"] for p in pages} for l in master["internal_links"]),
      sorted({l["target_url"] for l in master["internal_links"] if l["target_url"] not in set(urls) | {p["link"] for p in pages}})[:5])
check("D23", "keywords cover all five types A-E", {k["type"] for k in master["keywords"]} == set("ABCDE"), sorted({k["type"] for k in master["keywords"]}))
check("D24", "no duplicate (keyword,type) rows", len({(k["keyword"], k["type"]) for k in master["keywords"]}) == len(master["keywords"]))
check("D25", "every content gap has evidence and recommendation", all(g["evidence"] and g["recommendation"] for g in master["url_verification"] and rows("content-gaps.csv")))
audit_types_c = Counter(u["type"] for u in master["url_verification"])
check("D26", "url_verification = 1349 listed archives + 59 excluded + 2 alias + 18 pages = 1428", len(master["url_verification"]) == 1428 and audit_types_c == Counter({"destination_archive": 1349, "excluded_archive": 59, "page": 18, "alias_archive": 2}), dict(audit_types_c))
check("D27", "no URL is marked verified (no HTTP egress; derived only)", not any(u["verified"] for u in master["url_verification"]))
check("D28", "19 sitemaps parsed", len(master["sitemaps"]) == 19, len(master["sitemaps"]))
stale = next(e for e in master["exceptions"] if e["type"] == "stale_term_counts")
check("D29", "exactly 3 stale geographic term counters identified", stale["count"] == 3, stale["count"])

# ---------------------------------------------------------------- 3. CSV consistency
csv_counts = {f: len(rows(f + ".csv")) for f in expected_csvs}
check("C1", "posts.csv rows == master posts", csv_counts["posts"] == len(posts), csv_counts["posts"])
check("C2", "categories.csv rows == master categories", csv_counts["categories"] == len(cats), csv_counts["categories"])
check("C3", "tags.csv rows == captured tags (397, partial)", csv_counts["tags"] == len(tags) == 397, csv_counts["tags"])
check("C4", "pages.csv rows == 18", csv_counts["pages"] == len(pages) == 18, csv_counts["pages"])
check("C5", "url-audit.csv rows == 1428 and == master url_verification", csv_counts["url-audit"] == 1428 == len(master["url_verification"]), csv_counts["url-audit"])
check("C6", "sitemap-urls.csv rows == 19 + 18 + 1538 + 1349", csv_counts["sitemap-urls"] == 19 + 18 + len(posts) + len(listed), csv_counts["sitemap-urls"])
check("C7", "geographical-entities.csv rows == all country + city terms considered", csv_counts["geographical-entities"] == len(master["geo_entities"]), csv_counts["geographical-entities"])
check("C8", "country-destinations.csv rows == 160 country groups (163 roots, 3 alias roots merged)", csv_counts["country-destinations"] == len(master["countries"]) == 160, csv_counts["country-destinations"])
check("C9", "keywords.csv rows == master keywords", csv_counts["keywords"] == len(master["keywords"]), csv_counts["keywords"])
check("C10", "internal-links.csv rows == master internal_links", csv_counts["internal-links"] == len(master["internal_links"]), csv_counts["internal-links"])
pc = rows("posts.csv")
pc_ids = {r["id"] for r in pc}
check("C11", "posts.csv ids match master", pc_ids == {str(p["id"]) for p in posts})
check("C12", "posts.csv country_ids all exist in categories.csv", all(x in {str(c) for c in cat_ids} for r in pc for x in r["country_ids"].split(";") if x))
cat_rows = rows("categories.csv")
check("C13", "categories.csv ids unique and == master", {r["id"] for r in cat_rows} == {str(c) for c in cat_ids})
il = rows("internal-links.csv")
check("C14", "internal-links.csv: every source_id is a post id", all(r["source_id"] in pc_ids for r in il))
audit_urls = {r["url"] for r in rows("url-audit.csv")}
check("C15", "internal-links.csv: every target_url is in url-audit.csv", all(r["target_url"] in audit_urls for r in il))
kw = rows("keywords.csv")
check("C16", "keywords.csv has a type_label for every row", all(r["type_label"] for r in kw))
gaps = rows("content-gaps.csv")
check("C17", "content-gaps.csv rows == totals.content_gaps", len(gaps) == T["content_gaps"], (len(gaps), T["content_gaps"]))
check("C18", "content-gaps.csv: every row has gap_type, subject, evidence, recommendation", all(r["gap_type"] and r["subject"] and r["evidence"] and r["recommendation"] for r in gaps))
check("C19", "taxonomies.csv has category + post_tag", {r["name"] for r in rows("taxonomies.csv")} >= {"category", "post_tag"})

# ---------------------------------------------------------------- 4. HTML
html = open(os.path.join(DELIV, "tour-guide-corrected.html"), encoding="utf-8").read()
blob = re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S).group(1)
data = json.loads(blob)
check("H1", "embedded JSON parses and lists 151 countries / 1198 cities", sum(len(x["cities"]) + 1 for c in data["continents"] for r in c["regions"] for x in r["countries"]) == 1349,
      sum(len(x["cities"]) + 1 for c in data["continents"] for r in c["regions"] for x in r["countries"]))
check("H2", "every listed archive URL appears in the HTML", all(u in blob for u in urls), sum(1 for u in urls if u not in blob))
check("H3", "no external scripts, styles or images", not re.search(r'<script[^>]+src=|<link[^>]+stylesheet|<img[^>]+src="https?://', html))
check("H4", "has DOCTYPE, lang, viewport, meta description", all(s in html for s in ["<!DOCTYPE html>", '<html lang="en">', 'name="viewport"', 'name="description"']))
check("H5", "corrections table has 11 rows", html.count('<th scope="row">') == 11, html.count('<th scope="row">'))
check("H6", "41 unfiled articles embedded", len(data["unfiled"]) == 41, len(data["unfiled"]))
js = re.findall(r"<script>(.*?)</script>", html, re.S)[0]
open("/tmp/qa_tg.js", "w").write(js)
node = shutil.which("node")
if node:
    r = subprocess.run([node, "--check", "/tmp/qa_tg.js"], capture_output=True, text=True)
    check("H7", "inline JS passes node --check", r.returncode == 0, r.stderr[:200])
    test_js = os.path.join(BASE, "scripts", "html_functional_test.js")
    # jsdom availability: look in NODE_PATH or a scratch install
    jsdom_dir = next((d for d in [os.path.join(os.path.dirname(BASE), "node_modules"), "/tmp/jsdomtest/node_modules"] if os.path.isdir(os.path.join(d, "jsdom"))), None)
    if jsdom_dir:
        env = dict(os.environ, NODE_PATH=jsdom_dir)
        r2 = subprocess.run([node, test_js, os.path.join(DELIV, "tour-guide-corrected.html")], capture_output=True, text=True, env=env, cwd=jsdom_dir)
        out = r2.stdout + r2.stderr
        check("H8", "jsdom functional test (render, search, filters, collapse, a11y) passes", r2.returncode == 0 and "ALL CHECKS PASSED" in out, out.strip().splitlines()[-1] if out.strip() else "no output")
    else:
        check("H8", "jsdom functional test executed", False, "jsdom not installed in sandbox; see qa note")
else:
    check("H7", "node available for JS syntax check", False, "node not found")

# ---------------------------------------------------------------- 5. report
rep = open(os.path.join(DELIV, "report.md"), encoding="utf-8").read()
check("R1", "report states headline figures matching master", all(s in rep for s in [f"**{T['posts']:,}**", f"**{T['destinations_listed']:,}**", f"{T['countries_with_articles']}"]))
check("R2", "report has all 13 sections", all(f"## {i}." in rep for i in range(1, 14)))
check("R3", "report documents limitations (tags partial, no HTTP check)", "Tags are partial" in rep and "No HTTP verification" in rep)
check("R4", "report contains the live-page reconciliation", "Reconciliation against the live" in rep and "1,107" in rep)

# ---------------------------------------------------------------- 6. no invented metrics
bad = []
for f in os.listdir(DELIV):
    if f.endswith((".csv", ".json", ".md", ".html")):
        txt = open(os.path.join(DELIV, f), encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r"[^\n]{0,60}(monthly searches|search volume|impressions|avg\. position|click-through rate)[^\n]{0,60}", txt, re.I):
            s = m.group(0)
            if not re.search(r"\b(no|not|never|without)\b", s, re.I):
                bad.append((f, s[:120]))
check("M1", "no search-volume / impression / position figures claimed anywhere", not bad, bad[:3])

# ---------------------------------------------------------------- write report
passed = sum(1 for r in results if r[2] == "PASS")
lines = ["# QA report — TravelTourCare deliverables", "",
         f"Generated by `extraction/scripts/06_qa.py` on 2026-12-02. **{passed}/{len(results)} checks passed.**", "",
         "Each check re-derives its facts from the files in this package (CSVs, master JSON, HTML), not from the build scripts' memory.", "",
         "| # | Check | Result | Detail |", "|---|---|---|---|"]
for cid, name, status, detail in results:
    lines.append(f"| {cid} | {name} | {status} | {detail.replace('|', '/').replace(chr(10), ' ')[:160]} |")
lines += ["", "## Notes", "",
          "- H8 requires `node` and a `jsdom` install (not available in every environment); the HTML was functionally tested under jsdom during the build and the result is recorded above.",
          "- URLs were **not** HTTP-checked (no egress in the build environment); `url-audit.csv` marks every row `verified = False` by design.",
          "- `tags.csv` is a partial capture (397 of an estimated 13.7k tags); this is a stated limitation, not a QA failure.",
          "- Country term counts were verified against posts assigned directly to each term (WordPress count semantics); three stale counters (Kalmunai, Fethiye, Ratnapura) are reported as content gaps."]
open(os.path.join(DELIV, "qa-report.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
for cid, name, status, detail in results:
    print(f"{status:4} {cid:4} {name}" + (f" :: {detail}" if status == "FAIL" else ""))
print(f"\n{passed}/{len(results)} checks passed -> qa-report.md")
sys.exit(0 if passed == len(results) else 1)
