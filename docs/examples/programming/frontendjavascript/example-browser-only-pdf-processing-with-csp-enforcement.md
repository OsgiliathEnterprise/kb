---
title: Browser-Only PDF Processing Enforced by Content-Security-Policy
diataxis: Example
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/gaurang_learn/pdf-toolkit-where-your-files-cant-leave-the-browser-and-the-csp-enforces-it-jgn
date: 2026-12-31
keywords:
- knowledge-base
- frontend-javascript
- programming
- examples
---
# Browser-Only PDF Processing Enforced by Content-Security-Policy

A working pattern for file-processing tools where "we don't upload your files" is not a promise but an enforced invariant. The example project (Dokwise) runs 16 PDF/image tools entirely in the browser — no backend and no account — and uses a strict CSP so that *any* attempt to send data out (from app code or from a dependency buried in `node_modules`) is blocked by the browser itself. Offline operation requires caching the app assets and vendored OCR resources; OCR language data may be fetched on the first OCR run unless explicitly pre-cached.

## Architecture: static site + Web Workers

There is no server to upload to — it's a static site with no API and no file-processing backend, so files cannot accidentally reach a nonexistent endpoint. Processing runs on browser-capable libraries:

| Job | Library |
|-----|---------|
| Create / merge / split / edit PDFs | `pdf-lib` |
| Render, rasterize, extract text | `pdfjs-dist` |
| Image resize / compress / convert | Canvas + `OffscreenCanvas` |
| OCR | `tesseract.js` (WASM) |
| AES-256 PDF encryption | `@pdfsmaller/pdf-encrypt` on top of native `crypto.subtle` |

Each tool is a plain config object with a `process()` function; the shell UI (drop zone, options, progress bar, download) is shared. Heavy work runs in Web Workers that receive `ArrayBuffer`s and **transfer** results back rather than copying them:

```typescript
self.onmessage = async (event: MessageEvent<MergeRequest>) => {
  const { type, files } = event.data;
  if (type !== 'merge') return;

  const bytes = await mergePdfs(
    files.map((f) => ({ name: f.name, bytes: new Uint8Array(f.buffer) })),
  );
  const buffer = new ArrayBuffer(bytes.byteLength);
  new Uint8Array(buffer).set(bytes);
  self.postMessage({ type: 'success', buffer }, { transfer: [buffer] });
};
```

The `transfer` list makes the buffer a zero-cost move (the source becomes detached) instead of a structured-clone copy — important for multi-megabyte PDF payloads.

**Progress is a hard rule, not a nicety:** any operation that can take more than a second must post `{ type: 'progress', percent }`. Compressing a 200-page PDF on a phone shouldn't mean staring at a spinner wondering whether the tab froze — and since the work happens in a worker, the UI thread stays responsive regardless.

## The CSP turns the promise into an enforced rule

The production build injects:

```
default-src 'self';
script-src 'self' https://www.googletagmanager.com;
connect-src 'self' https://www.googletagmanager.com
            https://*.google-analytics.com https://*.analytics.google.com;
img-src 'self' data: blob:;
worker-src 'self' blob:;
object-src 'none';
frame-src 'none';
```

Every `fetch`, XHR, or WebSocket to a host not on the list **gets blocked by the browser** — regardless of whether the call comes from your code or from a transitive dependency. If a library quietly tries to phone home with user data, it fails loudly in the console instead of shipping silently. That is the difference between "trust us" and "the browser physically cannot send it anywhere except these hosts."

## Source enrichment: CSP caught a real OCR CDN dependency (2026-12-31)

The original article reports that `tesseract.js` downloads its worker, WASM core, and language data from a CDN by default. The Dokwise project vendored those assets (~30 MB) and configured same-origin paths:

```javascript
const worker = await Tesseract.createWorker('eng', Tesseract.OEM.LSTM_ONLY, {
  workerPath: '/tessdata/worker.min.js',
  corePath: '/tessdata/core',
  langPath: '/tessdata',
  gzip: true,
});
```

The language data is excluded from install-time precaching and cached on first OCR use, after which OCR works offline. A strict CSP is therefore useful not only for blocking exfiltration but also for exposing unintended third-party runtime dependencies.

## Reusable takeaways

1. **Make privacy claims architectural, not contractual.** A static site + strict CSP means exfiltration requires a CSP change (a visible code review event), not just discipline.
2. **`connect-src` is the egress firewall for web apps.** Audit it as carefully as you'd audit an outbound network policy: every listed host is a data-exit point.
3. **Workers + `transfer`** keep large binary work off the main thread without copying memory; pair with mandatory progress messages for long operations.
4. **WASM libraries (`tesseract.js`) make heavy processing (OCR) feasible client-side**, at the cost of initial download size — acceptable when the alternative is uploading documents to a third party.

## References

- [PDF Toolkit Where Your Files Can't Leave the Browser (and the CSP Enforces It) (DEV.to)](https://dev.to/gaurang_learn/pdf-toolkit-where-your-files-cant-leave-the-browser-and-the-csp-enforces-it-jgn)
- [MDN: Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP)

## Further Reading (added 2026-10-19 by KB Zookeeper audit)

- [Processing Content Security Policy violation reports · Mathias Bynens](https://mathiasbynens.be/notes/csp-reports) — mathiasbynens.be
- [Content Security Policy Browser Test](https://content-security-policy.com/browser-test/) — content-security-policy.com
- [Content Security Policy Level 3 (W3C spec)](https://w3c.github.io/webappsec-csp/) — the current spec revision; adds directives like `trusted-types`, `wasm-unsafe-eval` and `reporting-endpoints`, giving developers granular control over which content a page can load
