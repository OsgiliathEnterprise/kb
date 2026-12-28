---
title: Merge PDFs Entirely in the Browser with pdf-lib
diataxis: How-to Guide
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/unzipworld/merge-pdfs-in-the-browser-with-pdf-lib-no-server-no-uploads-3mc6
date: '2026-12-27'
keywords:
- knowledge-base
- frontend-javascript
- programming
- how-to
---
# Merge PDFs Entirely in the Browser with pdf-lib

`pdf-lib` can create a destination document, copy pages from each source document, and serialize the result without uploading files to a processing server. The official documentation describes it as pure JavaScript with no native dependencies, usable in browsers, Node, Deno, and React Native; it also supports splitting and merging documents.

## 1. Implement the merge function

```javascript
import { PDFDocument } from 'pdf-lib';

async function mergePdfs(files) {
  const merged = await PDFDocument.create();

  for (const file of files) {
    const bytes = await file.arrayBuffer();
    let source;
    try {
      source = await PDFDocument.load(bytes);
    } catch (error) {
      throw new Error(`Cannot load PDF: ${file.name}`);
    }

    const pages = await merged.copyPages(source, source.getPageIndices());
    pages.forEach(page => merged.addPage(page));
  }

  const output = await merged.save();
  return new Blob([output], { type: 'application/pdf' });
}
```

Array order determines page order. `copyPages` copies the required fonts, images, and annotations; pages are not re-rendered.

## 2. Download the result safely

`PDFDocument.save()` returns a `Uint8Array`; wrapping it in a `Blob` preserves the browser-only workflow. Create an object URL, trigger a download through an anchor element, and revoke the URL after the download starts so the browser can release it.

```javascript
const blob = await mergePdfs(files);
const url = URL.createObjectURL(blob);
const anchor = document.createElement('a');
anchor.href = url;
anchor.download = 'merged.pdf';
document.body.append(anchor);
anchor.click();
anchor.remove();
setTimeout(() => URL.revokeObjectURL(url), 1000);
```

## 3. Handle the main failure modes

- **Encrypted PDFs:** `pdf-lib` refuses encrypted files by default. Ask the user to remove the password and identify the affected filename.
- **Broken PDFs:** catch each load separately and report the filename instead of failing the whole batch silently.
- **Large files:** the complete operation uses browser memory. Show per-file progress and avoid promising that hundreds of scanned pages will work on low-memory phones.

The privacy property depends on the whole application: do not add an upload endpoint, and consider a restrictive CSP so unexpected network requests are blocked. For a broader browser-only PDF architecture with Web Workers and CSP enforcement, see [Browser-Only PDF Processing Enforced by Content-Security-Policy](../../../examples/programming/frontendjavascript/example-browser-only-pdf-processing-with-csp-enforcement.md).

## References

- [DEV.to article: merge PDFs in the browser with pdf-lib](https://dev.to/unzipworld/merge-pdfs-in-the-browser-with-pdf-lib-no-server-no-uploads-3mc6)
- [pdf-lib official documentation](https://pdf-lib.js.org/)
- [pdf-lib API documentation](https://pdf-lib.js.org/docs/api/)
- [PDFDocument: load, copyPages, and save return types](https://pdf-lib.js.org/docs/api/classes/pdfdocument)
