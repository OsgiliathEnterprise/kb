---
title: Client-Side Office-to-PDF and PDF Table Extraction with On-Demand WASM
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/ethan11/running-office-to-pdf-and-coordinate-pdf-table-extraction-locally-in-webassembly-4edb
date: 2026-12-01
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# Client-Side Office-to-PDF and PDF Table Extraction with On-Demand WASM

## Overview

Converting `.docx`/`.xlsx` to PDF — or extracting clean tables from a PDF — has historically required server-side LibreOffice or cloud APIs. This architecture ships both workflows **entirely client-side (0 bytes uploaded)** without bloating initial page loads, by treating the ~24 MB WebAssembly office engine as a lazy, verified, cached asset rather than part of the critical path.

## Architecture: On-Demand SHA-256-Verified WASM

The core problem: shipping a ~24 MB WASM office engine on initial page load would hurt every visitor, even those who never convert a document. The solution is a strict separation between the static shell and the heavy capability:

1. **Static core** — the site stays pure static HTML + lightweight JS. No WASM in the bundle, no conversion dependency for page loads.
2. **Triggered loading** — only when a user drops a `.docx` or `.xlsx` file does an **isolated Web Worker** stream `@oxidocs/wasm` (WebAssembly bindings for the OxiDocs Rust OOXML engine, which lays out documents the way Office does).
3. **Integrity verification before execution** — the Worker verifies the WASM module's **SHA-256 digest** before running it. This matters because a supply-chain compromise of the CDN/npm artifact would otherwise execute arbitrary code in the visitor's browser.
4. **Cache API caching** — once verified, the module is stored in the browser's `Cache API`, so repeat users get instant conversion without re-downloading.

For Excel workbooks there's a correctness subtlety: **local serial dates are passed into the engine before export**, so `TODAY()`/`NOW()` and cross-sheet formulas recalculate accurately instead of printing stale cached values. If a formula errors out, the exact sheet name and cell coordinates are reported rather than silently emitting wrong data.

## Coordinate-Based PDF Table Extraction

PDFs have no `<table>` tags — only positioned glyphs and vector lines. The extraction pipeline (using **PDF.js**):

1. Inspect text item bounding boxes (`x`, `y`, `width`, `height`) alongside drawn borders on the selected page.
2. Group aligned rows and columns to reconstruct tables — for both bordered and borderless layouts — with a user-draggable crop region and manual merging of wrapped continuation rows.
3. Detect numeric/currency columns, including localized headers and parenthesized negatives (accounting style).
4. Export as text-safe `.xlsx` or `.csv`.

This is the same reason server-side "smart" extraction (LibreOffice, cloud APIs) exists: table structure must be *inferred from geometry*, not read from markup. Doing it client-side means the document never leaves the machine — a real privacy property for financial documents, which is exactly where table extraction usually matters.

## Why This Pattern Is Reusable

The general recipe transfers to any heavy browser capability (OCR engines, video codecs, ML runtimes):

- Keep the initial bundle small; treat the heavy asset as an **on-demand feature**.
- Load it in a **Worker** so the main thread stays responsive during download/instantiation.
- **Pin and verify** the artifact (hash check) before executing untrusted-by-default third-party binaries.
- **Cache the verified result** so verification cost is paid once per version.

## Key Takeaways

1. A 24 MB capability does not have to be a 24 MB page load — lazy Worker loading + Cache API separates feature weight from shell weight.
2. Verifying a SHA-256 digest before executing WASM is the client-side equivalent of checking a package signature; it converts "trust the CDN" into "trust the pinned hash".
3. PDF table extraction is geometric inference (bounding boxes + border lines), not markup parsing — which is why it's hard and why doing it locally is a privacy win.

![Client-side WASM pipeline diagram](explanation-client-side-office-pdf-wasm-on-demand-loading.svg)

## References

- [Running Office-to-PDF and Coordinate PDF Table Extraction Locally in WebAssembly (DEV.to, source article)](https://dev.to/ethan11/running-office-to-pdf-and-coordinate-pdf-table-extraction-locally-in-webassembly-4edb)
- [@oxidocs/wasm on npm (WASM bindings for OxiDocs OOXML engines)](https://www.npmjs.com/package/@oxidocs/wasm)
