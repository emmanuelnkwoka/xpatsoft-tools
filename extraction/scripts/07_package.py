#!/usr/bin/env python3
"""Stage 10 - package deliverables + reproducible pipeline into one ZIP with a manifest."""
import hashlib
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DELIV = os.path.join(ROOT, "deliverables")
ZIP = os.path.join(DELIV, "traveltourcare-deliverables.zip")
QA = open(os.path.join(DELIV, "qa-report.md"), encoding="utf-8").read()
if "checks passed" in QA:
    line = next(l for l in QA.splitlines() if "checks passed" in l)
    passed, total = line.split("**")[1].split("/")[0], line.split("**")[1].split("/")[1].split(" ")[0]
    if passed != total:
        sys.exit(f"refusing to package: QA reports {passed}/{total}")

files = []
for f in sorted(os.listdir(DELIV)):
    fp = os.path.join(DELIV, f)
    if os.path.isfile(fp) and f != os.path.basename(ZIP) and not f.startswith("MANIFEST"):
        files.append((fp, f))
for sub in ("scripts", "raw", "merged"):
    d = os.path.join(ROOT, "extraction", sub)
    for f in sorted(os.listdir(d)):
        fp = os.path.join(d, f)
        if os.path.isfile(fp) and not f.endswith(".pyc"):
            files.append((fp, f"pipeline/{sub}/{f}"))
files.append((os.path.join(ROOT, "extraction", "model.json"), "pipeline/model.json"))

manifest = ["# MANIFEST — TravelTourCare deliverables (generated 2026-12-02)", "",
            "| Path | Bytes | SHA-256 |", "|---|---|---|"]
for fp, arc in files:
    h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    manifest.append(f"| {arc} | {os.path.getsize(fp):,} | {h} |")
manifest += ["", "Regenerate with: python3 extraction/scripts/01_merge.py && python3 extraction/scripts/02_taxonomy.py && "
             "python3 extraction/scripts/03_build.py && python3 extraction/scripts/04_tourguide.py && "
             "python3 extraction/scripts/05_report.py && python3 extraction/scripts/06_qa.py (paths assume the pipeline/ folder is placed at extraction/)."]
open(os.path.join(DELIV, "MANIFEST.md"), "w", encoding="utf-8").write("\n".join(manifest) + "\n")
files.append((os.path.join(DELIV, "MANIFEST.md"), "MANIFEST.md"))

with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for fp, arc in files:
        z.write(fp, arc)
print(f"packaged {len(files)} files -> {ZIP} ({os.path.getsize(ZIP)/1e6:.2f} MB)")
