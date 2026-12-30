---
title: Parse Avvo Directory Pages Without Collecting Contact Details
diataxis: Example
domain: programming
topic: web-scraping
source: DEV.to Tech News
source_url: https://dev.to/burahan/avvo-scraper-in-python-lawyer-ratings-reviews-and-pro-listings-by-city-53cb
date: '2026-12-30'
keywords:
- knowledge-base
- web-scraping
- programming
- examples
---
# Parse Avvo Directory Pages Without Collecting Contact Details

The source article and its linked repository demonstrate a Python/Scrape.do client for Avvo's public lawyer-directory pages. It extracts professional-directory fields rather than phone numbers, street addresses, photos, or review text.

![Avvo directory scraping and normalization pipeline](avvo-scraper-pipeline.svg)

## Concrete commands

The repository README provides these commands:

```bash
pip install avvo-scraper
export SCRAPEDO_TOKEN="your_token"
avvo-scraper lawyers "personal injury" IL Chicago --pages 3 -f csv -o chicago_pi.csv
avvo-scraper lawyers divorce CA "Los Angeles" --pages 2 -f json
```

The Python API accepts `max_pages`; for example, `scraper.lawyers("immigration", "TX", "Houston", max_pages=2)` returns rows with fields including `lawyer_id`, `city`, `state`, `review_score`, `review_count`, `avvo_rating`, `years_licensed`, `practice_areas`, and `is_pro`.

## Parsing details that matter

- Directory URLs follow `/<practice>-lawyer/<state>/<city>.html`, with `?page=N` for subsequent pages of 20 lawyers.
- Organic cards use `serp-card organic-card`; some have an additional `precached` class. Sponsored cards use different markup and should be excluded.
- `data-professional-id`, `data-is-pro`, and `data-rating` provide identifier, PRO status, and Avvo Rating. A missing rating is `None`, not zero.
- The `schema.org/Person` JSON-LD block supplies office city and state. Do not infer office location from the directory URL alone.
- The article's parser uses regular expressions plus JSON-LD fields and writes CSV. The repository includes retries, cross-page deduplication, a CLI, and offline fictional-fixture tests.

## Responsible-use checklist

1. Request only directory pages and pagination allowed by `robots.txt`; do not crawl search, review, contact, or messaging pages.
2. Keep the default two-second delay between requests and check Avvo's terms before commercial or large-scale use.
3. Keep to professional directory fields; do not collect contact details or review texts.
4. Sample across the page range. The source reports that early pages can be heavily PRO-sponsored, so page 1 alone is not a neutral city sample.
5. Treat ratings and review counts as separate measures and preserve missing values.

The source's live-run counts are source-reported, not independently reproduced here. The repository itself was retrieved successfully and declares an MIT licence.

## References

- [Original DEV.to article: Avvo Scraper in Python](https://dev.to/burahan/avvo-scraper-in-python-lawyer-ratings-reviews-and-pro-listings-by-city-53cb)
- [avvo-scraper repository and README](https://github.com/bugrahansss/avvo-scraper)
- [Scrape.do service used by the example](https://scrape.do/)
