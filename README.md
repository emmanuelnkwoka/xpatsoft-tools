# xpatsoft-tools

Repository tools and data packages produced for the xpatsoft-tools workspace.

## TravelTourCare site data extraction (2026-12-02)

`deliverables/` holds a complete, reconciled snapshot of traveltourcare.com's content model
(1,538 posts, 1,541 categories, 151 country guides, 1,349 destination archives) with a corrected
`/tour-guide/` directory rebuild, 12 CSV exports, a master JSON dataset, report and QA report.

- Start with [`deliverables/README.md`](deliverables/README.md) and [`deliverables/report.md`](deliverables/report.md).
- Open `deliverables/tour-guide-corrected.html` in a browser for the corrected directory.
- `deliverables/traveltourcare-deliverables.zip` contains everything, including the pipeline.
- Pipeline scripts live in `extraction/scripts/` (01_merge → 02_taxonomy → 03_build → 04_tourguide → 05_report → 06_qa → 07_package);
  raw REST captures in `extraction/raw/`.
