---
title: Make WebSocket Tests Match the Production Node.js Version
diataxis: How-to Guide
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/postadoo/our-tests-passed-on-node-24-then-the-feature-failed-on-node-20-3477
date: '2026-12-26'
keywords:
- knowledge-base
- frontend-javascript
- programming
- how-to
---
# Make WebSocket Tests Match the Production Node.js Version

A WebSocket feature can pass tests on a developer machine and fail in production because the runtime global is not present. The source article's fix was to use the `ws` package consistently and test against a real local relay.

## Runtime caveat

Do not assume that every Node 20 runtime lacks `WebSocket`. The [official Node.js documentation](https://nodejs.org/api/globals.html#websocket) says the global was added in **v21.0.0 and v20.10.0**, became available without the experimental flag in **v22.0.0**, and was no longer experimental in **v22.4.0**. Check the exact production version and flags rather than relying on a broad Node 20/24 distinction:

```bash
node --version
node -p "typeof WebSocket"
```

The global is a browser-compatible **client** API; Node.js does not provide a built-in WebSocket server implementation in the documented version.

## Consistent cross-version fix

1. Install `ws` and use its client implementation everywhere:

   ```bash
   npm install ws
   ```

   ```js
   import WebSocket from "ws";
   ```

2. Add a test that removes the global fallback and talks to a real local relay. The article's harness pattern is:

   ```js
   const own = globalThis.WebSocket;
   delete globalThis.WebSocket;
   try {
     // publish a note to a local test relay through the ws client
   } finally {
     globalThis.WebSocket = own;
   }
   ```

3. Run the same test on the production Node version. Do not convert every connection failure into a misleading "relay offline" error; separate constructor/runtime errors from network failures.

## References

- [DEV.to RSS article: tests passed on Node 24 but failed on Node 20](https://dev.to/postadoo/our-tests-passed-on-node-24-then-the-feature-failed-on-node-20-3477)
- [Node.js official globals documentation: WebSocket](https://nodejs.org/api/globals.html#websocket)
- [ws package repository](https://github.com/websockets/ws)
