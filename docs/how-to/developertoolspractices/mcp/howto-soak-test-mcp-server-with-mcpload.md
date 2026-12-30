---
title: How to Soak-Test Your MCP Server Before AI Agents Do It for You (mcpload)
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/atulmishra/how-to-soak-test-your-mcp-server-before-ai-agents-do-it-for-you-2jc3
date: 2026-10-03
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# How to Soak-Test Your MCP Server Before AI Agents Do It for You (mcpload)

Most MCP servers get tested the same way: connect one client, call a few tools by hand, ship it. Then real agents show up — dozens of sessions at once, three tool calls in parallel, sessions that never get closed. The failures don't look like crashes; they look like memory creeping up for hours, a p95 that slowly doubles, or `Session not found` errors that only appear once you run two replicas behind a load balancer.

This note walks through finding those problems on your own machine in under an hour using [mcpload](https://github.com/atul121001/mcpload), an open-source (Apache-2.0) load and soak tester for MCP servers built on [k6](https://k6.io/).

## What a "soak test" actually checks

A load test asks *how much can it take?* A soak test asks *does it stay healthy over time?* mcpload's soak run has three phases:

1. **Warm-up** — load ramps up; startup growth (caches, connection pools) is allowed here.
2. **Steady load** — a constant stream of agent sessions for 30 minutes.
3. **Cool-down** — no load for 5 minutes; memory should come back down.

A leak is flagged only if memory grows steadily during the load window (slope above a limit, with a good linear fit) **or** doesn't return near baseline during cool-down. "Memory went up" alone is not a leak — most servers grow a bit at startup, and treating that as a leak causes false alarms.

Each simulated agent does what a real one does: `initialize` → `tools/list` → 1–5 rounds of 3 parallel `tools/call` with think time → close the session.

## Step 1 — Install mcpload

Since v0.4.0 the release is a **single `mcpload` program** — the k6 engine (built with xk6-mcpload) is embedded and extracted to the user cache on first use, so there's no separate k6 binary to install. Current documentation offers several install paths:

```bash
# Try without a global install (Node.js 18+)
npx mcpload run --url http://localhost:5101/mcp

# Global npm install
npm install -g mcpload

# macOS / Linux install script
curl -fsSL https://raw.githubusercontent.com/atul121001/mcpload/main/install.sh | sh

# Homebrew
brew install atul121001/tap/mcpload

# Docker (mount the working directory for reports)
docker run --rm -v "$PWD:/work" ghcr.io/atul121001/mcpload run --url http://localhost:5101/mcp
```

On Windows (PowerShell):

```powershell
irm https://raw.githubusercontent.com/atul121001/mcpload/main/install.ps1 | iex
```

During the 2026-12-29 check, [GitHub Releases](https://github.com/atul121001/mcpload/releases/latest) resolved to **v0.5.0**. Manual download: grab `mcpload_0.5.0_linux_amd64.tar.gz` (or `darwin_arm64`, `darwin_amd64`, `windows_amd64.zip`), unpack, and run `./mcpload version`. The archive holds the single program plus a `scenarios/` folder for reference; verify with `checksums.txt` (SHA-256). On macOS, if Gatekeeper complains, run `xattr -d com.apple.quarantine mcpload` once.

> **Version note:** this walkthrough was written against v0.1.2, whose archives bundled a separate `k6` binary. The repository README describes **v0.6 as an early release** and says stdio support arrived in v0.6.0; verify the exact release tag before pinning a version. Current docs say SSE is not supported.

## Step 2 — Start the server in Docker

Running the server in a container gives it fixed resources and lets mcpload read its memory from Docker:

```bash
docker run -d --name mcp-under-test -p 127.0.0.1:5101:5101 -e PORT=5101 \
  --cpus 2 --memory 1g \
  node:22-slim npx -y @modelcontextprotocol/server-everything@2026.8.31 streamableHttp
```

Wait until `docker logs mcp-under-test` shows `listening on port 5101`. The example uses the official MCP reference server, `server-everything`.

## Step 3 — A one-minute smoke test

```bash
./mcpload run --url http://localhost:5101/mcp --duration 1m \
  --env 'TOOL_MIX={"echo":3,"get-sum":2,"get-tiny-image":1}' \
  --env 'TOOL_ARGS={"echo":{"message":"hello"},"get-sum":{"a":2,"b":3}}'
```

`TOOL_MIX` picks which tools to call and how often. **Only include tools that are safe to call thousands of times** — no tools that send email, write to production, or call paid APIs. Without it, mcpload calls every tool the server lists, with arguments generated from each tool's schema. You should see `mcpload result: PASS`.

## Step 4 — The 38-minute soak

```bash
./mcpload run --url http://localhost:5101/mcp --scenario soak \
  --soak-min 30 --warmup-min 3 --cooldown-min 5 --env RATE=2 \
  --env 'TOOL_MIX={"echo":3,"get-sum":2,"get-tiny-image":1}' \
  --env 'TOOL_ARGS={"echo":{"message":"hello"},"get-sum":{"a":2,"b":3}}' \
  --sampler docker --container mcp-under-test \
  --out soak.json --html soak.html
```

`RATE=2` means two new agent sessions start every second — about 3,600 sessions over the 30 minutes. `--sampler docker` records the container's memory every 10 seconds.

## What was measured (reference server)

On a laptop with the container limited to 2 CPUs and 1 GiB, running `server-everything` 2026.8.31 (TypeScript SDK 1.31):

- **3,780 sessions, 49,227 requests, 0 errors**
- **Memory flat**: ~136 MiB, growing 0.12 MiB/min against a 1 MiB/min limit, and back near baseline after cool-down
- **p95 latency steady at ~21 ms** for all three tools over the full 30 minutes

Stepping load from 5 to 80 concurrent agents (2 minutes each):

| Concurrent agents | Tool calls/s | p95 |
| --- | --- | --- |
| 5 | 40 | 23 ms |
| 10 | 81 | 21 ms |
| 20 | 172 | 22 ms |
| 40 | 333 | 25 ms |
| 80 | 534 | 178 ms |

Throughput scaled linearly up to 40 agents; at 80, latency rose sharply but there were still zero errors. On 2 cores, the knee for this workload lies between 40 and 80 concurrent agents. These are numbers from one laptop run of a demo server with trivial tools — not a benchmark, and they say nothing about production deployments. The point is that you now know *where* your limits are before your users find them.

![Diagram 1 — howto-soak-test-mcp-server-with-mcpload](howto-soak-test-mcp-server-with-mcpload-excalidraw-1.svg)

## Things worth testing on your own server

- **Behind a load balancer.** If your server uses stateful sessions (`Mcp-Session-Id`), run two replicas without sticky sessions and use `--scenario lb-check`. mcpload counts `session_not_found` errors separately.
- **Sessions that never close.** Agents crash and drop connections. If your server keeps per-session state, the soak's cool-down shows whether it's ever freed.
- **Bursts.** `--scenario burst` floods `initialize` and then ramps to 200 agents at once.

A subtle failure mode worth checking (raised in the article's comments): child-process cleanup on agent cancellation. When an agent times out or crashes mid tool-call, the HTTP transport tears down cleanly but the server may leave underlying workers (ripgrep, shell) running — memory looks stable while file descriptors and zombie slots run out. Current stdio documentation says mcpload stops the whole process tree it starts; for HTTP servers, explicitly verify child-process cleanup rather than assuming container memory sampling catches it.

## What's new since this was written (v0.4–v0.6)

The project moved fast after the original article. Worth knowing if you're starting fresh on a current release:

- **`mcpload capacity`** — instead of hand-stepping load like the table above, it binary-searches concurrency (`--from 10 --to 1000`) and reports the estimated number of agents your server can hold within budgets.
- **Baseline regression checks** — `run --baseline report.json` (path or URL) adds a `regression` verdict with per-tool p95/p99/error-rate/memory deltas; the GitHub Action compares every PR against `main`, and a "soak-tested" badge is available.
- **Workload profiles** — `--workload profile.yaml` runs weighted business flows with test data and per-flow budgets, replacing ad-hoc `TOOL_MIX` for realistic traffic shapes.
- **Local stdio servers** (v0.6.0) — `run --command "node server.mjs"` load-tests a server that runs as a subprocess: start-up cost, head-of-line blocking, per-process leaks and stdout pollution, with `--sampler process` tracking RSS and open fds across the live server processes.
- **Chaos restart** — `--chaos-restart 30s --chaos-container <name>` restarts your own container mid-run to test session recovery (recovery verdict). Never used on containers mcpload didn't name.
- **`mcpload demo up|down`** — spins up the bundled healthy and deliberately-broken demo servers via embedded compose files, no clone needed.
- Reports are now `report.json` (stable schema v1) + self-contained `report.html`; `validate`, `render`, `compare` and `upload` subcommands work on the JSON.

## Run it in CI

There's a GitHub Action that runs the test on every pull request and posts a per-tool table as a PR comment:

```yaml
- uses: atul121001/mcpload-action@v1
  with:
    url: http://localhost:8080/mcp
    vus: '10'
    duration: 2m
    p95-ms: '800'
```

## Current documentation check (2026-12-29)

The current repository documentation adds several important details beyond the original walkthrough:

- **Transports:** remote HTTP and local stdio servers are supported (stdio since v0.6.0); SSE is not supported. A stdio target can be supplied directly:

  ```bash
  ./mcpload run --command "node server.mjs" --scenario isolation \
    --env SLOW_TOOLS=generate_report --env PARALLEL=5
  ```

  For stdio, one simulated agent means one server process. `--command` is executed directly (not through a shell), and `lb-check`, `version-skew`, `--chaos-restart`, and `--calls-url` are not available for stdio targets.
- **More failure modes:** current scenarios include `version-skew` for rolling deploys, `isolation` for one slow tool starving others, `long-lived` for session age, `reconnect-storm` for reconnect/restart behavior, and `oauth-refresh` for token expiry under load. The docs also describe automatic handling of the stateless MCP protocol dated 2026-07-28.
- **Safety:** only load-test servers you own or are authorized to test. Stdio commands run with your permissions and environment; pass secrets through `--command-env`, not command-line arguments.

## References

- [How to soak-test your MCP server before AI agents do it for you (DEV.to)](https://dev.to/atulmishra/how-to-soak-test-your-mcp-server-before-ai-agents-do-it-for-you-2jc3)
- [mcpload repository](https://github.com/atul121001/mcpload)
- [k6 — load testing platform](https://k6.io/)
- [mcpload installation guide](https://github.com/atul121001/mcpload/blob/main/docs/guide/getting-started.md)
- [mcpload scenarios and verdicts](https://github.com/atul121001/mcpload/blob/main/docs/guide/scenarios-and-verdicts.md)
- [mcpload local stdio servers](https://github.com/atul121001/mcpload/blob/main/docs/guide/stdio.md)
