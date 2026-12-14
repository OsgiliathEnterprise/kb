---
title: Why Black Boxes Over PDF Text Are Not Redaction — and How Flat-Raster Pixel
  Burn-In Fixes It
diataxis: Explanation
domain: security-privacy
topic: document-security
source: DEV.to Tech News
source_url: https://dev.to/solcrafttools/why-drawing-a-black-box-over-a-pdf-doesnt-redact-it-and-how-to-burn-pixels-locally-in-js-32
date: 2026-12-14
keywords:
- knowledge-base
- document-security
- security-privacy
- explanations
---
# Why Black Boxes Over PDF Text Are Not Redaction — and How Flat-Raster Pixel Burn-In Fixes It

Drawing a black rectangle over confidential text in a PDF and saving is one of the most
persistent data-leak mechanisms in court filings, press releases, and financial documents.
The words underneath are not removed — they are merely painted over.

## The core concept: a black box is a drawing, not a deletion

In the PDF object model, a black rectangle annotation is **just another vector object drawn
on top of the text stream**. The text operators (`Tj` / `TJ`) that emit the hidden characters
remain fully intact in the content stream. Anyone can recover them with:

- `Ctrl+A` → `Ctrl+C` in any PDF viewer (select-all grabs hidden text), or
- `pdftotext input.pdf -` on the command line (extracts every hidden character in seconds).

## Three additional hidden leaks in "redacted" PDFs

Checking the raw bytes of a naively redacted PDF usually reveals three more leak vectors
beyond the visible black box:

1. **Unapplied `/Redact` annotations** — markup boxes sitting in the `/Annots` array that
   were never *applied* (i.e. they never modified the content stream). Real redaction in the
   PDF spec is an *operation* (apply the annotation, rewrite the stream), not a visual state.
2. **Metadata packets** — the `/Info` dictionary (`/Author`, `/Creator`, `/Producer`,
   `/Title`, `/Subject`, `/Keywords`) and embedded XMP XML streams (`<?xpacket`) frequently
   carry usernames, internal file names, and software versions.
3. **Incremental `%%EOF` revisions** — PDFs saved incrementally *append* changes to the end
   of the file. The original unredacted page objects can still sit intact earlier in the
   byte stream. More than one `%%EOF` marker means prior revisions are still recoverable.

![Leak vectors and burn-in pipeline](pdf-fake-redaction-leak-vectors.svg)

## Detecting fake redaction locally (two-pass scanner)

A leak scanner can verify whether an "already redacted" PDF is actually safe, entirely
client-side with **PDF.js**:

**Pass A — operator-list vector overlap check.** Pull both `page.getTextContent()` (word
bounding boxes in page coordinates) and `page.getOperatorList()` (low-level drawing
commands). Track the current transformation matrix (CTM) stack (`OPS.save`, `OPS.restore`,
`OPS.transform`) and fill colors (`OPS.setFillRGBColor`, `OPS.setFillGray`,
`OPS.setFillCMYKColor`). Whenever the stream paints a dark filled rectangle
(`OPS.rectangle` + `OPS.fill` / `OPS.eoFill`), transform its corners into page space and
test intersection against live text items:

```js
// Simplified intersection check between a dark filled rect and live text items
function hasHiddenTextUnderDarkRect(darkRect, textItems) {
  return textItems.some((item) => {
    if (!item.str || !item.str.trim()) return false;
    const overlapX = Math.min(darkRect.x2, item.x2) - Math.max(darkRect.x1, item.x1);
    const overlapY = Math.min(darkRect.y2, item.y2) - Math.max(darkRect.y1, item.y1);
    return overlapX > 2 && overlapY > 2;
  });
}
```

**Pass B — raw byte & annotation inspection.** High-level parsers often hide older
incremental saves, so also inspect the raw `Uint8Array` buffer (respecting chunk boundaries
so markers split across 2 MiB reads are not missed):

- Count `%%EOF` markers — more than 1 indicates incremental revision history.
- Check `page.getAnnotations()` for unapplied `/Redact` or `/Square` markup objects.
- Inspect both PDF.js metadata and raw `/Info` dictionary keys plus XMP streams.

## True irreversible redaction: the flat-raster burn-in pipeline

Editing raw PDF text streams directly (`Tj` / `TJ` operators) is notoriously fragile:
custom font encodings, kerning splits, ligatures, CJK CID fonts, and clipped form XObjects.
To guarantee **zero recoverable text** across arbitrary PDFs, the robust approach is a
4-stage flat-raster pipeline:

1. **Render to local canvas** — PDF.js renders each page at 150, 200, or 300 DPI while
   normalizing page rotation (0/90/180/270°).
2. **Burn opaque pixels into the raster** — each confirmed redaction box paints solid
   opaque RGB pixels directly onto the `<canvas>` buffer, permanently destroying the
   underlying pixels before encoding.
3. **Rebuild a clean PDF from scratch** — instead of mutating the original, `pdf-lib`
   creates a brand-new empty `PDFDocument`, embeds only the flattened page images, and
   saves with `updateMetadata: false`. Zero original text streams, zero `/Annots`,
   zero embedded files, zero prior `%%EOF` revisions.
4. **Post-burn self-verification** — re-open the exported `Uint8Array` and assert:
   0 selectable text items, 0 `/Info`/XMP fields, 0 annotations/form fields/embedded
   files, exactly 1 compacted `%%EOF`, and 100% opaque target pixels inside every masked
   region via `getImageData`. Independent cross-checks with Python's `pypdf`, `PyMuPDF`,
   and `pdfminer` (including rotated pages) confirm 0 extracted text.

```js
const cleanDoc = await PDFLib.PDFDocument.create();
// Embed flattened raster pages only: zero original text streams,
// zero /Annots, zero embedded files, zero prior %%EOF revisions.
const cleanBytes = await cleanDoc.save({ updateMetadata: false });
```

## Auto-detection safety: ReDoS on user-supplied regexes

Pattern-based PII detection (emails, phones, SSN, EIN, MOD-97 IBANs, Luhn-validated card
numbers, API keys) usually allows custom `/regex/i` rules. That opens a **ReDoS**
(catastrophic backtracking) hole that freezes the browser tab. A static guard should reject
nested quantifiers, backreferences, and unbounded wildcards *before* compiling any
user-supplied regex, and route every detected hit through a visual review queue before
burning.

## Key takeaways

- A visual black box is cosmetic; redaction must destroy the underlying data.
- Verify with independent extractors (`pdftotext`, `pypdf`, `PyMuPDF`, `pdfminer`), not the
  viewer you used to redact.
- Multiple `%%EOF` markers in a file are a red flag for recoverable prior revisions.
- Rasterizing and rebuilding from scratch is the only approach robust to exotic font/encoding
  structures.

## References

- Original article: [Why Drawing a Black Box Over a PDF Doesn't Redact It (And How to Burn Pixels Locally in JS)](https://dev.to/solcrafttools/why-drawing-a-black-box-over-a-pdf-doesnt-redact-it-and-how-to-burn-pixels-locally-in-js-32)
- Related in KB: [Postgres 3-2-1 Backups With restic](../../../how-to/cloudinfrastructure/dataprotection/howto-postgres-321-backups-restore-drill.md) (same "verify, don't trust" principle)
