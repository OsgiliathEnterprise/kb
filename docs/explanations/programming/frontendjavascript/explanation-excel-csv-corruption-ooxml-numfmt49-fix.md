---
title: Excel Data Corruption in CSV Exports and the Minimal OOXML numFmtId=49 Fix
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/pavelbelov/why-excel-turns-18-digit-ids-into-720592e18-and-how-a-25-kb-ooxml-writer-fixes-it-231k
date: 2026-12-08
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# Excel Data Corruption in CSV Exports and the Minimal OOXML numFmtId=49 Fix

## Three silent corruptions when users double-click a CSV

1. **Long numeric IDs lose digits past position 15.** Excel stores every numeric cell as an IEEE-754 `double` (53-bit significand ≈ 15 significant decimal digits; JS `Number.MAX_SAFE_INTEGER` = 9,007,199,254,740,991). `7205918472910482914` displays as `7.20592E+18` and is *stored* as `7205918472910480000`. One Ctrl+S and the original digits are gone forever.
2. **Leading zeros vanish:** ZIP `00451` → `451`, SKU `00912` → `912`.
3. **Ratios/codes become dates:** `3-4` → `4-Mar`, `10/12` → `12-Oct`, `May-24` → a serial date integer.

CSV has **no type metadata**, so Excel's auto-parser guesses per cell. The usual hacks all misfire: the `'00451` apostrophe trick leaves literal apostrophes for pandas/Postgres/Google Sheets; `="72059..."` formula wrapping breaks downstream parsers and trips formula-injection warnings; "use Power Query instead" works for analysts, not report downloaders.

## The clean fix: write real .xlsx, protect only fragile cells

An `.xlsx` is a ZIP of a handful of XML parts (`[Content_Types].xml`, `_rels/.rels`, `xl/workbook.xml`, `xl/worksheets/sheet1.xml`, `xl/styles.xml`). Force **only fragile cells** to Text — keep real numbers numeric so `SUM()` and PivotTables keep working.

### Step 1 — classify fragile strings before writing

Detect three protected reasons (`long-number`, `leading-zero`, `date-like`) after normalizing NBSP/zero-width chars and U+2212 minus. Key regex choices:

```ts
const PURE_LONG_DIGITS_RE = /^[+-]?\d{12,}$/;      // 12, not 16: Excel switches to
                                                   // scientific notation at 12 digits in General format
const LEADING_ZERO_RE = /^[+-]?0\d+$/;              // "0" and "0.5" must not match
const DATE_LIKE_NUMERIC_RE = /^\d{1,2}[/-]\d{1,2}(?:[/-]\d{1,2})?$/;  // 3-4, 10/12
// plus May-24 / 24-May month-name variants
```

### Step 2 — lock protected cells: `numFmtId="49"` + `t="inlineStr"`

Two OOXML details that are easy to get wrong:

1. Define an explicit **Text style** in `xl/styles.xml` using built-in **`numFmtId="49"` (`@`)**:
   `<xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>`
   Why not just a string cell? A string cell under `General` (`s="0"`) looks fine until a user double-clicks and presses Enter — Excel then **re-parses it as a number and destroys the ID anyway**. `numFmtId=49` survives editing.
2. Write protected cells as **inline strings** — no sharedStrings table needed, which dramatically shrinks the implementation and enables streaming:
   ```xml
   <c r="A2" s="2" t="inlineStr"><is><t xml:space="preserve">7205918472910482914</t></is></c>
   ```
   while a real price stays numeric: `<c r="D2" s="5" t="n"><v>64820</v></c>`.

### Step 3 — the two bugs that trigger Excel's "Corrupted File" dialog

- **Illegal XML 1.0 characters / unpaired UTF-16 surrogates** in scraped HTML tables (C0 controls `\u0000–\u0008`, `\u000B`, `\u000C`, `\u000E–\u001F`; truncated emoji). Even one invalid code point → "We found a problem with some content in file.xlsx". Strip them before XML-escaping, and enforce Excel's **32,767-char cell limit without splitting a surrogate pair** at the boundary (check if char at position 32766 is a high surrogate, then cut at 32765).
- **ZIP packaging:** `fflate`'s `zipSync` (~8 KB minified/gzipped) writes the parts at level 6 — the whole workbook generator lands at **~25 KB** vs ~900 KB for SheetJS, synchronous in a tab or Web Worker, zero network calls.

## Decision summary

| Need | Use |
|---|---|
| Fragile IDs must survive double-click + edit | `.xlsx` with `numFmtId="49"` + `t="inlineStr"` |
| Numbers must aggregate (SUM, pivots) | Keep `t="n"` native numeric cells |
| Tiny client-side footprint | Hand-rolled OOXML + `fflate` (~25 KB) |
| Heavy spreadsheet features (formulas, styles, charts) | A real library (SheetJS etc.) — don't roll your own |

Sanity-check behavior before committing to a writer: open a long-ID CSV in Excel vs the fixed `.xlsx` and inspect `xl/worksheets/sheet1.xml` directly inside the ZIP.

## References

- [Why Excel Turns 18-Digit IDs into 7.20592E+18 (and How a 25 KB OOXML Writer Fixes It) — DEV.to](https://dev.to/pavelbelov/why-excel-turns-18-digit-ids-into-720592e18-and-how-a-25-kb-ooxml-writer-fixes-it-231k)
- [ECMA-376 Office Open XML: Spreadsheet Markup Language](https://www.ecma-international.org/publications-and-standards/standards/ecma-376/) (numFmt 49 = Text format)
- Related in KB: [[explanation-client-side-office-pdf-wasm-on-demand-loading]], [[explanation-pdf-compression-internals]]
