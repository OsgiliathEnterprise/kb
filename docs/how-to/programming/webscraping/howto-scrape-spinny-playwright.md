---
title: 'Scrape Spinny listings with Playwright: scroll batches, sidecar status, and
  dedupe by SKU'
diataxis: How-to Guide
domain: programming
topic: web-scraping
source: DEV.to Tech News
source_url: https://dev.to/jcarter07/how-to-scrape-spinny-car-listings-with-python-2fmf
date: '2026-12-27'
keywords:
- knowledge-base
- web-scraping
- programming
- how-to
---
# Scrape Spinny listings with Playwright: scroll batches, sidecar status, and dedupe by SKU

> **Access boundary:** the source article says Spinny's terms prohibit automated access and limit reuse. Read the current terms and `robots.txt`, keep collection low-rate, and obtain permission before commercial or regular use. This note documents the technical behavior; it does not grant authorization.

The important implementation detail is that `--pages` does not mean URL pagination. Spinny listings are single, infinitely scrolling pages, and `?page=N` is silently ignored: the server returns the first page with HTTP 200. The initial HTML can also be only a shell while the car grid arrives later through a background request.

## 1. Install one browser engine

Use Python 3.9+ and a virtual environment. Install only one of the repository's browser engines; the requirements pins are mutually unsatisfiable when all engines are installed together.

```bash
git clone https://github.com/2scraper/spinny-scraper
cd spinny-scraper
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-playwright.txt
playwright install chromium
```

The repository also provides Selenium and pyppeteer requirement files. A remote CDP endpoint can avoid installing local Chromium.

## 2. Run a bounded listing collection

For one make in one city, use a city-scoped filter URL and request a bounded number of scroll batches:

```bash
python playwright_scraper.py \
    --url "https://www.spinny.com/used-maruti-suzuki-cars-in-bangalore/s/" \
    --pages 12 --format both --out blr_maruti
```

Here `--pages 12` requests up to 12 batches of approximately 20 cars, not 12 numbered pages. The output prefix produces JSON, CSV, and a `.meta.json` sidecar. A city in the URL is important: the repository documents exit code 4 when a listing URL lacks one.

To inspect a single car's detail fields, use the same tool in detail mode:

```bash
python playwright_scraper.py --mode detail --out top_car --url "CAR_DETAIL_URL"
```

Detail mode can add exact odometer readings, owner count, registration year, color, seating capacity, and insurance validity.

## 3. Treat the sidecar as part of the result

Before analysis, inspect the sidecar rather than trusting a successful exit alone:

- `status: partial` with exit code 6 means the run was incomplete; rerun or investigate before drawing conclusions.
- `stop_reason: scroll_stalled` indicates that the grid stopped growing before the requested target.
- `duplicates_dropped` records repeated cars removed within a run.
- `completeness` can compare rows collected with the site's advertised total, but that total is live inventory and changes between runs.

The scraper refuses `--concurrency` above 1 because there is no numbered page URL to assign to workers. Separate filter URLs can be collected independently, but runs can still overlap.

## 4. Deduplicate across exports

The same `sku` identifies a car in listing and detail modes. Deduplicate by `sku` before joining exports or fitting a price model; do not rely on fuzzy title matching. For price comparisons, prefer `price_all_in` when the goal is the buyer's total asking cost rather than the displayed card price.

![Spinny pagination versus scrolling batches](spinny-scroll-pagination.svg)

## References

- [Original DEV.to tutorial — How to Scrape Spinny Car Listings with Python](https://dev.to/jcarter07/how-to-scrape-spinny-car-listings-with-python-2fmf)
- [spinny-scraper repository and README](https://github.com/2scraper/spinny-scraper)
