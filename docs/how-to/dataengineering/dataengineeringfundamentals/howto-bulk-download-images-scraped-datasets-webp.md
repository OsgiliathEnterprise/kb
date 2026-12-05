---
title: Bulk-Download Every Image From a List of Web Pages or a Scraper Dataset (and
  Convert to WebP)
diataxis: How-to Guide
domain: data-engineering
topic: Data-Engineering-Fundamentals
source: DEV.to Tech News
source_url: https://dev.to/rel8ble/how-to-download-every-image-from-a-list-of-web-pages-or-a-scraper-dataset-and-convert-to-webp-1e3c
date: 2026-12-04
keywords:
- knowledge-base
- Data-Engineering-Fundamentals
- data-engineering
- how-to
---
# Bulk-Download Every Image From a List of Web Pages or a Scraper Dataset (and Convert to WebP)

**Goal:** You scraped 2,000 products and every row has an `images` array of URLs — or you just have a list of web pages. You need the actual files: resized, in WebP, with stable names, ready for a Shopify import, a product feed, or an ML dataset. This howto covers the four steps that make bulk image downloading reliable, plus a concrete Apify-actor implementation with measured results.

## Step 1 — Find images the way pages actually ship them

`<img src>` alone misses most of them. Real pages hide images in:

- Lazy-load attributes: `data-src`, `data-srcset`, `data-lazy-src`
- `srcset` — take the **largest candidate**, not the first
- `<picture>` sources (responsive variants)
- `og:image` meta tags
- JSON-LD `image` / `logo` fields

Read all of those, not just `img[src]`.

## Step 2 — Detect the format from the bytes, not the URL

`photo.jpg?w=800` is often a WebP. `/image/12345` has no extension at all. **Sniff the first bytes** (magic numbers) to know what you actually received before you convert or name the file — trusting the URL silently mislabels files and breaks downstream dedup and conversion.

## Step 3 — Drop icons and duplicates before you pay for storage

- A `minWidth` of **100–300 px** removes tracking pixels, icons, and spacer GIFs.
- Hashing the content (**SHA-256**) removes the same photo served under five different CDN URLs.

Do both *before* storing: storage and (in paid services) per-image billing are charged on what you keep.

## Step 4 — Resize and convert in the same pass

A max width of **1,200 px** in WebP is usually **5–10× smaller** than the original JPEG and good enough for a store or dataset. Do resize + conversion in the same pass as the download, not as a second job over stored files — you avoid storing full-size originals at all.

## Concrete implementation (Apify actor example)

The source article uses its [Bulk Image Downloader](https://apify.com/rel8ble/bulk-image-downloader) actor ($0.50 per 1,000 saved images; failed, filtered, and duplicate images are free). It accepts image URLs, page URLs, or another scraper's dataset ID.

**From a scraper's product dataset:**

```json
{
  "datasetId": "YOUR_DATASET_ID",
  "datasetFields": ["images", "variants.*.image"],
  "outputFormat": "webp",
  "maxWidth": 1200,
  "minWidth": 200,
  "keyValueStoreName": "product-photos",
  "fileNaming": "original"
}
```

**From a list of pages (Python):**

```python
# pip install apify-client
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("rel8ble/bulk-image-downloader").call(run_input={
    "pageUrls": [
        "https://books.toscrape.com/catalogue/page-1.html",
        "https://books.toscrape.com/catalogue/page-2.html"
    ],
    "allowedTypes": ["jpeg", "png"],
    "minWidth": 300
})
for img in client.dataset(run["defaultDatasetId"]).iterate_items():
    if img["status"] == "saved":
        print(img["width"], img["height"], img["fileUrl"])
```

Each output row carries `fileUrl` (a signed link that opens without a token), `sha256`, `pageUrl`, `altText`, `foundIn` (`img`, `meta`, `json-ld`, `picture`, …) and `status`. With a **named key-value store**, re-running on the same pages only downloads (and charges for) new image URLs — which makes it a cheap scheduled monitor.

## Measured results from the article's test runs

| Test | Result |
| --- | --- |
| 50 catalogue pages of books.toscrape.com | 1,000 of 1,000 covers in **4.5 s** |
| 20 pages + 2 Wikipedia articles + a docs site, WebP at max width 400 | **24.9 MB in → 3.8 MB out** (~6.5×) |

Sample rows: `jpeg 500×333, 22,803 B → a210b3bb607a54f5.jpg`; `png 500×375, 120,581 B → aaa6a61e05d96ae7.png`.

## Limits and cautions

- **Plain HTTP only, no JavaScript rendering** — infinite-scroll galleries need a browser-based scraper first; pass *its* dataset into this step.
- Only download images you have the right to copy (licensing/ToS).
- The four steps (multi-source discovery, byte-level format detection, size+hash filtering, same-pass resize/convert) are service-agnostic — they apply equally to a hand-rolled Python pipeline with `requests` + Pillow.

## References

- [How to download every image from a list of web pages or a scraper dataset (and convert to WebP)](https://dev.to/rel8ble/how-to-download-every-image-from-a-list-of-web-pages-or-a-scraper-dataset-and-convert-to-webp-1e3c) (DEV.to, source article; author maintains the actor — disclosed in the article)
- [Bulk Image Downloader actor on Apify](https://apify.com/rel8ble/bulk-image-downloader)
