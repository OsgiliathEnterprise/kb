---
title: How to Add and Test a Health Check Endpoint for an MCP Server
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/hassann/mcp-server-health-check-endpoint-how-to-add-and-test-one-1fai
date: 2026-12-18
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# How to Add and Test a Health Check Endpoint for an MCP Server

The MCP specification **does not define a health check endpoint** — `/health`, `/healthz`, `/ready` are web/Kubernetes conventions you must add yourself. The Streamable HTTP transport (spec 2026-07-28) defines a single MCP endpoint accepting POST only; a `GET` against your MCP path returns 405 on modern servers because the 2026-07-28 revision **removed the HTTP GET endpoint**. "Is my MCP server alive?" therefore decomposes into three questions with three probes.

[howto-mcp-server-health-check-probes.excalidraw](howto-mcp-server-health-check-probes.svg) — the three probe layers (process / protocol / usability) and the liveness-vs-readiness split.

## Step 1 — Add liveness and readiness routes (outside MCP, outside auth)

Mount cheap routes next to the MCP handler. No auth, no database, no upstream calls on `/health`:

```js
import express from "express";
const app = express();
app.use(express.json());

// Liveness: process is up. No auth, no downstream calls.
app.get("/health", (_req, res) => res.status(200).json({ status: "ok" }));

// Readiness: only say yes when the server can really serve MCP.
app.get("/ready", async (_req, res) => {
  const ok = await backingApiIsReachable(); // your own cheap check
  res.status(ok ? 200 : 503).json({ ready: ok });
});

app.post("/mcp", handleMcpRequest);
```

Follow the Kubernetes probe semantics: failing **liveness** ⇒ container restart; failing **readiness** ⇒ pull from the load balancer only. A probe that calls your upstream API turns an upstream blip into a fleet-wide restart loop — keep `/health` shallow and put dependency checks on `/ready`. Never put probe routes behind the agent token.

## Step 2 — Protocol probe: `ping` vs `server/discover`

| Spec version | Probe | Healthy answer |
| --- | --- | --- |
| ≤ 2025-11-25 | `ping` | `{"jsonrpc":"2.0","id":1,"result":{}}` |
| 2026-07-28 | `server/discover` (ping removed) | `resultType: "complete"` + `supportedVersions` + `capabilities` |

The 2026-07-28 revision requires version metadata on every request, so a bare `server/discover` gets a 400. Working form:

```bash
curl -s https://gmailmcp.googleapis.com/mcp/v1 \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "MCP-Protocol-Version: 2026-07-28" \
  -H "Mcp-Method: server/discover" \
  -d '{"jsonrpc":"2.0","id":"d1","method":"server/discover","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}'
```

Gotchas:
- Servers may answer **both spec eras** (Google's Gmail MCP answers `ping` *and* `server/discover`): a probe that only knows `ping` silently stops meaning anything after you upgrade the spec version.
- The discover result carries `ttlMs`/`cacheScope` — if a cache answers your probe, it isn't probing.
- On 2026-07-28, an unsupported requested version must return **400 with `UnsupportedProtocolVersionError`** listing supported versions — log that list to know whether client or server needs the fix.

## Step 3 — Usability probes, from cheapest to most meaningful

1. **Process:** `GET /health` → 200 within timeout. (every few seconds)
2. **Protocol:** `ping` / `server/discover` returns a result, not a JSON-RPC error. (every few seconds)
3. **Contract:** `tools/list` returns the tool names your agents depend on — a bad deploy that drops a tool fails here. (~every minute; costs real calls)
4. **Dependency:** one read-only `tools/call` succeeds against the backing service.
5. **Auth path:** an unauthenticated call is **refused with 401** — proves the gate is closed. A 200 here pages immediately.

## Step 4 — Test from the command line / CI

One-shot check with the MCP Inspector CLI (exit 0, prints `serverInfo`, `capabilities`, negotiated `protocolVersion`; JSON error line on stderr for scripting):

```bash
npx @modelcontextprotocol/inspector --cli https://gmailmcp.googleapis.com/mcp/v1 \
  --transport http --method initialize
```

For repeatable scenarios, any API-testing CLI that can chain requests + assertions works as a deploy gate (`-r junit` in CI, fail the job on non-zero exit).

## Decide reactions before writing probes

| Failed probe | Likely cause | Reaction |
| --- | --- | --- |
| `GET /health` timeout | hung process / closed port | restart |
| protocol probe errors | broken MCP handler, version mismatch | pull from rotation, alert |
| `tools/list` missing a tool | bad deploy | roll back |
| read-only tool call fails | backing API/credentials down | 503 on `/ready`, alert |
| unauth call returns 200 | auth gate open | page immediately |

## References

- [Original guide (DEV.to / Apidog blog)](https://dev.to/hassann/mcp-server-health-check-endpoint-how-to-add-and-test-one-1fai)
- [MCP Streamable HTTP transport, spec 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http)
- [MCP 2026-07-28 changelog (ping removal, server/discover)](https://modelcontextprotocol.io/specification/2026-07-28/changelog)
- [Kubernetes liveness/readiness/startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- Related KB note: `explanation-mcp-protocol-era-silent-downgrade-2026-07-28.md` (same folder)
