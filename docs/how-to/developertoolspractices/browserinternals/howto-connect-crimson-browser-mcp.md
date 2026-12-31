---
title: Connect to Crimson Browser's Local MCP Server
diataxis: How-to Guide
domain: developer-tools-practices
topic: browser-internals
source: DEV.to Tech News
source_url: https://dev.to/nandan_das_369/i-built-an-open-source-android-browser-with-zero-jni-a-tablet-split-view-and-a-built-in-mcp-server-166i
date: 2026-12-31
keywords:
- knowledge-base
- browser-internals
- developer-tools-practices
- how-to
---
# Connect to Crimson Browser's Local MCP Server

Crimson Browser v1.0.0 can expose a Streamable HTTP MCP server on Android. It is disabled by default and listens on `127.0.0.1:9222/mcp`.

## Forward the port and list tools

From the connected host:

```bash
adb forward tcp:9222 tcp:9222

curl -X POST http://127.0.0.1:9222/mcp \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

A random bearer token is required. Available tools include navigation (`goto`, `back`, `forward`, `markdown`, `links`, `screenshot`), interaction (`click`, `fill`, `press`, `scroll`), and tab management (`list`, `open`, `switch`, `close`).

## MCP client configuration

```json
{
  "mcpServers": {
    "crimson-browser": {
      "url": "http://127.0.0.1:9222/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_TOKEN"
      }
    }
  }
}
```

## Security boundaries

- Keep MCP off unless needed; it binds to loopback rather than the Wi-Fi network.
- The server rejects requests containing an `Origin` header to reduce browser-based access.
- It does not expose private tabs, saved cookies, or passwords.
- A visible “Agent connected” banner and Stop control are provided.
- Forms, purchases, deletion, and sending actions require confirmation, including actions triggered through `click` or `Enter`.

The bundled native browser engine is pre-alpha and its custom TLS code had not been third-party audited when the article was published. Use the hardened System WebView path for banking, logins, DRM, and other sensitive sessions.

## Release and installation verification

The v1.0.0 release page identifies an `arm64-v8a` **debug APK**, released on 31 December 2026 for Android 9+ devices. The article reports a 25 MB APK and SHA-256 `5f00fb041c63dec83ecb6cbdb5b1878fb38e571af7e5894b5ad1f6390bd74502`; the release is signed with CI's debug key. Verify the artifact before installation:

```bash
adb install -r crimson-browser-arm64-debug.apk
```

Treat this as a debug/test build, not a production-signed release. The repository and release also confirm the MIT license and the loopback-only MCP security controls described above.

## References

- [DEV.to article — Crimson Browser architecture and MCP server](https://dev.to/nandan_das_369/i-built-an-open-source-android-browser-with-zero-jni-a-tablet-split-view-and-a-built-in-mcp-server-166i)
- [Crimson Browser source repository](https://github.com/nandandas2407-web/crimson-browser)
- [v1.0.0 release](https://github.com/nandandas2407-web/crimson-browser/releases/tag/v1.0.0)
