---
title: Browser-Side MP4 Rendering with WebCodecs and mp4-muxer (Zero Database, Mobile-Safe)
diataxis: Example
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/publora/our-wrapped-renders-the-mp4-in-the-browser-no-database-pao
date: '2026-12-10'
keywords:
- knowledge-base
- frontend-javascript
- programming
- examples
---
# Browser-Side MP4 Rendering with WebCodecs and mp4-muxer

A "Spotify Wrapped"-style year-in-review generator (stats.publora.com) that renders an animated report **and a real MP4 file entirely in the browser** — no screen recording, no video backend, no database. The three design rules: no database (no user numbers stored server-side), output must be a normal MP4 postable anywhere, and it must work on a phone. Concrete, production-tested WebCodecs patterns worth stealing.

![WebCodecs MP4 pipeline](diagram-webcodecs-mp4-pipeline.svg)

## Core encode loop (canvas scene → H.264)

The *same canvas scene code* that animates on the page is re-drawn frame by frame; each frame becomes a `VideoFrame`, goes into a WebCodecs `VideoEncoder`, and the encoded chunks are handed to [mp4-muxer](https://github.com/Vanilagy/mp4-muxer). It encodes faster than realtime:

```js
for (let i = 0; i < total; i++) {
  scene.draw(i / FPS);
  const f = new VideoFrame(canvas, { timestamp: Math.round(i * 1e6 / FPS) });
  enc.encode(f, { keyFrame: i % 60 === 0 });
  f.close();
  while (enc.encodeQueueSize > 6) await new Promise(r => setTimeout(r, 4));
}
```

Four details that had to be right for phones:

1. **H.264 profile probing**: mobile support varies by profile, so the app tries **five configurations in order** and uses the first one `VideoEncoder.isConfigSupported` accepts.
2. **Encoder backpressure**: if `enc.encodeQueueSize` climbs past **6 frames**, the producer waits (`setTimeout(4)` poll). Without this, a slow phone piles frames into the queue and dies.
3. **`fastStart: 'in-memory'` in mp4-muxer** puts the MP4 index (moov atom) at the **front of the file** — social networks and phone players handle that far better.
4. **Never encode audio in the browser if you can avoid it**: the three music tracks are already AAC, so they **strip the 7- or 9-byte ADTS header** off each frame and hand the **raw AAC frames** straight to the muxer — far simpler and faster than browser audio encoding.

## Privacy architecture

- Single **Cloudflare Worker**; sign-in via OAuth with **PKCE**.
- Access token lives only in an **encrypted HttpOnly cookie on the device, 24 h TTL**.
- The report is fetched from the API **on every page open**; nothing about the user's year is persisted ("no database, because we didn't want to keep anyone's numbers").

## Server fallback when the browser can't

Some browsers lack `VideoEncoder`; some phones are too slow. The fallback keeps determinism by reusing the **same scene code** server-side:

- Each video gets **its own Durable Object**, which starts a **Cloudflare container with no internet access** running the scene code + **ffmpeg**; it shuts down after **5 idle minutes**.
- A **second Durable Object counts server-rendered videos per day**; past the quota it returns **429** and the page falls back to the browser path.
- Measured cost of one server video (measured 4 Dec 2026): **~110 s CPU ≈ $0.005** (with memory); file deleted within minutes.

## Caveats

- `VideoFrame` from canvas requires the canvas to stay paintable; `f.close()` each frame to avoid GPU memory leaks.
- Keyframe cadence (`i % 60 === 0`) trades file size vs seek-ability; 1 keyframe/sec at 60 fps is a sane default for social uploads.
- Third-party gap in their stack: the LinkedIn API can't list a user's own posts, so public-profile posts are read via a third-party scraper (HarvestAPI) that receives only the profile URL, cached **in the browser** for a day — an example of keeping even third-party leakage client-side.

## References

- **DEV.to — Our Wrapped renders the MP4 in the browser. No database.**: [https://dev.to/publora/our-wrapped-renders-the-mp4-in-the-browser-no-database-pao](https://dev.to/publora/our-wrapped-renders-the-mp4-in-the-browser-no-database-pao)
- **mp4-muxer (Vanilagy)**: [https://github.com/Vanilagy/mp4-muxer](https://github.com/Vanilagy/mp4-muxer)
- **Live demo**: [https://stats.publora.com/](https://stats.publora.com/)
- Related in KB: browser APIs replacing npm packages (`explanation-browser-apis-replacing-npm-packages.md`), browser-only PDF processing under CSP (`example-browser-only-pdf-processing-with-csp-enforcement.md`)
