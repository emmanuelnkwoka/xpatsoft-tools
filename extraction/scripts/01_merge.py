#!/usr/bin/env python3
"""Merge raw extraction chunks into validated intermediate JSON.

Raw posts were captured as fetch_page chunks whose boundaries can split a JSON
token in half, so posts are recovered with a tolerant scanner rather than
json.loads on the raw text. Categories / tags / pages were written as clean
arrays and are parsed directly.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

RAW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "merged")
os.makedirs(OUT, exist_ok=True)

# --- repairs for known transcription defects in the hand-persisted chunks ---
REPAIRS = [
    ("canguages-laws-2026", "cannabis-laws-2026"),
    ("traveltourcare.com\\/314\\/walvis-bay", "traveltourcare.com\\/namibia\\/walvis-bay"),
    ("traveltourcare.com\\/arc\\/get-cannabis-in-gyumri", "traveltourcare.com\\/armenia\\/get-cannabis-in-gyumri"),
    ("traveltourcare.com.com\\/", "traveltourcare.com\\/"),
    (" Assigning false", ""),
    ('"215-10-30T08:33:14"', '"2025-10-30T08:33:14"'),
    ("\\/libya\\/cannabis-in-liberia-2026\\/", "\\/libya\\/cannabis-in-libya-2026\\/"),
    ("sharjah-cannabis-laws-2026", "cannabis-in-sharjah"),
    ("2025-08-15T11:00:34", "2025-08-15T11:00:55"),
]

FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.S)


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        txt = fh.read()
    for a, b in REPAIRS:
        txt = txt.replace(a, b)
    return txt.strip()


def load_clean_json(path):
    txt = read_text(path)
    txt = FENCE_RE.sub("", txt).strip()
    return json.loads(txt)


def post_files():
    """Return post chunk paths ordered by (page, chunk)."""
    items = []
    for name in os.listdir(RAW):
        m = re.match(r"^posts_p(\d+)(?:_c(\d+))?\.txt$", name)
        if not m:
            continue
        page = int(m.group(1))
        chunk = int(m.group(2)) if m.group(2) is not None else 0
        items.append((page, chunk, os.path.join(RAW, name)))
    items.sort()
    return [p for _, _, p in items]


ID_RE = re.compile(r'"id":(\d+)')
FIELD_RES = {
    "date": re.compile(r'"date":"([^"]+)"'),
    "modified": re.compile(r'"modified":"([^"]+)"'),
    "link": re.compile(r'"link":"((?:[^"\\]|\\.)*)"'),
    "title": re.compile(r'"title":\{"rendered":"((?:[^"\\]|\\.)*)"\}'),
    "categories": re.compile(r'"categories":\[([0-9,\s]*)\]'),
    "tags": re.compile(r'"tags":\[([0-9,\s]*)\]'),
}


def scan_posts():
    chunks = []
    for path in post_files():
        txt = read_text(path)
        # drop markdown fences that wrap the first/last chunk of a page
        txt = re.sub(r"^```json\s*", "", txt)
        txt = re.sub(r"\s*```$", "", txt)
        chunks.append(txt)
    stream = "".join(chunks)

    marks = list(ID_RE.finditer(stream))
    posts, rejected = [], []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(stream)
        seg = stream[m.start():end]
        pid = int(m.group(1))
        rec = {"id": pid}
        for key, rx in FIELD_RES.items():
            fm = rx.search(seg)
            if not fm:
                continue
            val = fm.group(1)
            if key in ("categories", "tags"):
                rec[key] = [int(x) for x in re.findall(r"\d+", val)]
            elif key == "link":
                rec[key] = val.replace("\\/", "/").replace('\\"', '"')
            else:
                rec[key] = val.encode().decode("unicode_escape") if "\\u" in val else val
        link = rec.get("link", "")
        ok = (
            link.startswith("https://traveltourcare.com/")
            and "categories" in rec
            and ".." not in link
            and " " not in link
        )
        if not ok:
            rejected.append((pid, link[:90]))
            continue
        rec["slug"] = link.rstrip("/").rsplit("/", 1)[-1]
        posts.append(rec)

    # de-duplicate (a page boundary split can yield the same id twice)
    seen, uniq, dups = {}, [], []
    for rec in posts:
        if rec["id"] in seen:
            dups.append((rec["id"], seen[rec["id"]]["link"], rec["link"]))
            continue
        seen[rec["id"]] = rec
        uniq.append(rec)
    uniq.sort(key=lambda r: r["id"])
    return uniq, dups, rejected


def main():
    posts, dups, rejected = scan_posts()

    categories = []
    for name in sorted(os.listdir(RAW)):
        if re.match(r"^categories_p\d+\.txt$", name):
            categories.extend(load_clean_json(os.path.join(RAW, name)))
    cat_ids = {c["id"] for c in categories}
    assert len(cat_ids) == len(categories), "duplicate category ids"

    tags = []
    tag_files = []
    for name in os.listdir(RAW):
        m = re.match(r"^tags_p(\d+)\.txt$", name)
        if m:
            tag_files.append((int(m.group(1)), os.path.join(RAW, name)))
    for _, path in sorted(tag_files):
        tags.extend(load_clean_json(path))

    pages = load_clean_json(os.path.join(RAW, "pages.txt"))

    # posts referencing a category id that the taxonomy endpoint never returned
    unknown = defaultdict(list)
    for rec in posts:
        for cid in rec.get("categories", []):
            if cid not in cat_ids:
                unknown[cid].append(rec["id"])

    json.dump(posts, open(os.path.join(OUT, "posts.json"), "w"), indent=0)
    json.dump(categories, open(os.path.join(OUT, "categories.json"), "w"), indent=0)
    json.dump(tags, open(os.path.join(OUT, "tags.json"), "w"), indent=0)
    json.dump(pages, open(os.path.join(OUT, "pages.json"), "w"), indent=0)

    print("posts      :", len(posts))
    print("categories :", len(categories))
    print("tags       :", len(tags))
    print("pages      :", len(pages))
    print("dup ids    :", len(dups))
    for d in dups[:20]:
        print("   ", d)
    print("rejected   :", len(rejected))
    for r in rejected[:20]:
        print("   ", r)
    print("unknown cat ids referenced by posts:", dict(unknown))
    ids = [p["id"] for p in posts]
    print("post id range:", min(ids), "-", max(ids))
    print("gaps in id sequence (first 40):",
          [b for a, b in zip(ids, ids[1:]) if b - a > 500][:40])


if __name__ == "__main__":
    main()
