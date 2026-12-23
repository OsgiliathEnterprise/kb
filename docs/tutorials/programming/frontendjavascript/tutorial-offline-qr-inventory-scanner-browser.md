---
title: Build an Offline QR Inventory Scanner with BarcodeDetector and IndexedDB
diataxis: Tutorial
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/deluxi_yabu/how-to-build-a-60fps-offline-qr-code-inventory-scanner-in-the-browser-barcodedetector-indexeddb-480l
date: 2026-12-22
keywords:
- knowledge-base
- frontend-javascript
- programming
- tutorials
---
# Build an Offline QR Inventory Scanner with BarcodeDetector and IndexedDB

This tutorial builds the core of an offline inventory PWA: camera scanning, duplicate-scan suppression, an atomic stock decrement, and printable QR labels. No backend is required for the local workflow.

![Offline QR inventory data path](offline-qr-inventory-pipeline.svg)

## 1. Start the camera and detector

`BarcodeDetector` requires a secure context, has limited browser availability, and is experimental; MDN also notes support in Web Workers. Check for support and use the `barcode-detector/pure` fallback shown below only when the native API is absent.

```js
const stream = await navigator.mediaDevices.getUserMedia({
  video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } },
  audio: false
});
videoEl.srcObject = stream;
videoEl.setAttribute('playsinline', 'true');
await videoEl.play();

const Detector = 'BarcodeDetector' in window
  ? window.BarcodeDetector
  : (await import('barcode-detector/pure')).BarcodeDetector;
const detector = new Detector({ formats: ['qr_code'] });
```

For the native API, optionally verify that `await BarcodeDetector.getSupportedFormats()` includes `qr_code` before constructing the detector. MDN also lists several image inputs accepted by `detect()`, including `HTMLVideoElement`, `ImageBitmap`, `OffscreenCanvas`, `VideoFrame`, `Blob`, and `ImageData`; handle camera and detector errors explicitly when falling back.

A request for 60 fps is a target, not a guarantee. Measure detection latency on the actual phone.

## 2. Prevent overlapping detections and duplicate scans

Do not start a new `detect(video)` call every animation frame without waiting for the previous promise. An `inFlight` lock queues at most one detection. A per-payload cooldown prevents one held QR code from decrementing stock repeatedly.

```js
const lastScanned = new Map();
let inFlight = false;
let stopped = false;

async function tick() {
  if (stopped) return;
  if (!inFlight && videoEl.readyState >= HTMLMediaElement.HAVE_ENOUGH_DATA) {
    inFlight = true;
    try {
      const codes = await detector.detect(videoEl);
      const now = performance.now();
      for (const code of codes) {
        const payload = code.rawValue.trim();
        const previous = lastScanned.get(payload) ?? 0;
        if (payload && now - previous >= 1500) {
          lastScanned.set(payload, now);
          await onBinScanned(payload);
          break;
        }
      }
    } finally {
      inFlight = false;
    }
  }
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
```

Return a cleanup function that sets `stopped = true` and stops every media track.

## 3. Make the stock decrement atomic

Update `items` and append to `scan_events` in one `readwrite` IndexedDB transaction. Keep all requests and mutations inside the request callback; do not insert an `await` that lets the transaction become inactive. IndexedDB transactions start when created, not at the first request, and automatically commit when no requests or other outstanding work remain. Constraint violations, quota errors, and uncaught handler exceptions can abort the transaction.

```js
export function applyOfflineScanDelta(db, binId, delta = -1) {
  return new Promise((resolve, reject) => {
    const tx = db.transaction(['items', 'scan_events'], 'readwrite');
    const getReq = tx.objectStore('items').get(binId);
    let updatedItem;

    getReq.onsuccess = () => {
      const current = getReq.result;
      if (!current) {
        tx.abort();
        reject(new Error(`Unknown bin: ${binId}`));
        return;
      }
      const nextQty = Math.max(0, Number(current.qty || 0) + delta);
      updatedItem = { ...current, qty: nextQty, updatedAt: new Date().toISOString() };
      tx.objectStore('items').put(updatedItem);
      tx.objectStore('scan_events').add({
        id: crypto.randomUUID(), binId, delta,
        resultingQty: nextQty, ts: updatedItem.updatedAt
      });
    };
    tx.oncomplete = () => resolve(updatedItem);
    tx.onerror = () => reject(tx.error);
    tx.onabort = () => reject(tx.error || new Error('Transaction aborted'));
  });
}
```

The transaction completing, rather than the individual `put`, is the commit point.

## 4. Generate calibrated vector labels

For an Avery 5160 sheet, the article and companion repository use a 3 × 10 grid on US Letter paper. Each label is 66.675 × 25.4 mm, or 189 × 72 PostScript points. True point coordinates avoid the browser print scaling that can misalign CSS grids.

Install the companion CLI (Node.js 18 or newer) and print a calibration sheet before using sticky labels. The CLI also supports `-f thermal4x6` for 4×6 thermal labels and `--qr-ec` for QR error-correction level.

```bash
npm install -g avery-5160-qr-bin-labels
qr-bin-labels --calibration-sheet -f avery5160 -o calibration.pdf
qr-bin-labels -i examples/bins.csv --start-cell 8 \
  --offset-x-mm 1.2 --offset-y-mm -0.5 -o bin-labels.pdf
```

Print at **Actual size / 100%**, verify the 50 mm ruler, and calibrate offsets with a plain-paper test. For thermal printers, keep each QR module wide enough to survive heat bloom.

## References

- [Original DEV.to tutorial](https://dev.to/deluxi_yabu/how-to-build-a-60fps-offline-qr-code-inventory-scanner-in-the-browser-barcodedetector-indexeddb-480l)
- [MDN: Barcode Detection API](https://developer.mozilla.org/en-US/docs/Web/API/Barcode_Detection_API)
- [Companion label generator and CLI](https://github.com/LiuZhiXiong/avery-5160-qr-bin-labels)
- [MDN: IDBTransaction](https://developer.mozilla.org/en-US/docs/Web/API/IDBTransaction) — transaction lifetime, auto-commit, and abort behavior.
