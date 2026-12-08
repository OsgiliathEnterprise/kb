---
title: 'Per-Agent Toolsets with Docker MCP Gateway: Profiles, Interceptors, and Container
  Inspection'
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: DZone AI/ML
source_url: https://dzone.com/articles/docker-mcp-agent-toolsets
date: 2026-12-08
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# Per-Agent Toolsets with Docker MCP Gateway: Profiles, Interceptors, and Container Inspection

**Problem:** one AI assistant + one MCP server is manageable; add a second assistant and a teammate, and a server change means editing several client configs. Docker MCP Gateway runs MCP servers in containers; **profiles** let clients reuse a chosen server configuration; **interceptors** enforce per-call policy.

**The control-plane model — three separate decisions, three separate mechanisms:**

| Decision | Control |
|---|---|
| Which tools a client *sees* | profile (server list + `tools` allowlist) |
| What a server container *can access* | container settings (socket mounts, user, CPU/memory) |
| Whether a particular *call* proceeds | interceptor (inspects arguments before execution) |

Each client starts its **own gateway process** (stdio); the shared resource is configuration, not one daemon serving every client.

## 1. Define a Profile

A profile is a named collection of server definitions. The client selects it at gateway startup and the gateway exposes only its selected tools:

```json
{
  "version": 1,
  "id": "lab_backend",
  "name": "lab_backend",
  "servers": [
    {
      "type": "image",
      "image": "mcp-profiles-lab/backend:1",
      "tools": ["order_summary", "release_preview"],
      "snapshot": {
        "server": {
          "name": "lab-backend", "title": "Lab backend tools", "type": "server",
          "image": "mcp-profiles-lab/backend:1",
          "description": "Deterministic backend tools built from this repository"
        }
      }
    }
  ]
}
```

Gotchas:
- The embedded `snapshot.server` carries the server definition — **update both image fields** when replacing the image.
- Listing a tool in `tools` makes it discoverable; argument-level checks need an interceptor (below).
- Keep discovery stable by disabling dynamic management tools in `profiles/docker-config.json`: `{"features": {"dynamic-tools": "disabled"}}` — otherwise a connected client could use management tools to add servers or switch profiles.

CLI equivalents (feature must be enabled first: `docker mcp feature enable profiles`, or the `MCPWorkingSets` flag on Docker Desktop):

```bash
docker mcp profile tools production --disable-all github
docker mcp profile tools production --enable github.list_repos --enable github.search_code
docker mcp gateway run --profile production   # mutually exclusive with --servers / --enable-all-servers
```

OAuth credentials are an exception to profile isolation — they are **shared across all profiles**.

## 2. Connect Clients, Then Verify the Boundary

Each client selects its profile through a wrapper (`docker mcp gateway run --profile lab_backend`, via stdio). Verify without a language model: list tools per client and make one example call; also confirm that calling a backend tool **through the web profile fails**.

Inspect the container that actually executes a tool (wrapper passes `--cpus=1 --memory=256Mb`; server Dockerfile sets `USER 10001:10001`):

```bash
docker ps --filter label=<project>=tool-server
docker inspect CONTAINER_ID --format '{{json .HostConfig}}'
docker inspect CONTAINER_ID --format '{{json .Config.User}}'
```

Expected: `NanoCpus: 1000000000`, `Memory: 268435456` (256 MiB), `Privileged: false`, user `"10001:10001"`, and **no Docker socket mount** in the tool container. The gateway holds the socket (it must ask the engine to start tool containers) — substantial engine control, so run trusted code on a dev machine. Note what this does *not* do: it does not deny outbound network or make the filesystem read-only.

## 3. Gate Arguments with an Interceptor

A profile makes `release_preview` discoverable for both staging and production requests; the interceptor distinguishes them before the server runs the tool:

```
--interceptor=before:exec:/lab/scripts/policy.sh
```

Format is `when:type:path` with `when ∈ {before, after}` and `type ∈ {exec, docker, http}`. For `exec`, the script runs via `/bin/sh -c` inside the gateway container; the tool-call request (before) or response (after) arrives as JSON on **stdin**; to reject/replace, write a JSON response to **stdout**; anything on **stderr** goes to gateway logs. Keep diagnostics off stdout — stray stdout replaces the response.

## 4. Distribute and Verify

Profiles, images, wrapper, and policy travel together with consistent versions. Push profiles through an OCI registry; for registry images switch both image references to **digest** references before pushing. After a pull, re-check discovery and one representative call.

The lab's verifier (`scripts/verify.py`) checks simultaneous client tool lists, results, policy outcomes, container settings, disconnect cleanup, and profile sharing in one pass — model your own acceptance test on it.

## Decision Rule

Change the **profile** when a job needs different tools; change **container settings** when a server needs different resources/access; change the **interceptor** when a decision depends on call arguments. The profile name alone establishes no access boundary — verify each control where it takes effect.

## References

- **DZone — How to Give Each AI Agent Its Own Toolset With Docker MCP Gateway Profiles (source walkthrough, pinned repo commit f673d82)**: [https://dzone.com/articles/docker-mcp-agent-toolsets](https://dzone.com/articles/docker-mcp-agent-toolsets)
- **Docker — MCP profiles (official docs)**: [https://docs.docker.com/ai/mcp-catalog-and-toolkit/profiles/](https://docs.docker.com/ai/mcp-catalog-and-toolkit/profiles/)
- **Docker — `docker mcp gateway run` flag reference**: [https://docs.docker.com/reference/cli/docker/mcp/gateway/run/](https://docs.docker.com/reference/cli/docker/mcp/gateway/run/)
- **docker/mcp-gateway — interceptor examples README**: [https://github.com/docker/mcp-gateway/blob/main/examples/interceptors/README.md](https://github.com/docker/mcp-gateway/blob/main/examples/interceptors/README.md)
- **docker/mcp-gateway — profiles docs**: [https://github.com/docker/mcp-gateway/blob/main/docs/profiles.md](https://github.com/docker/mcp-gateway/blob/main/docs/profiles.md)
- Related notes: [[howto-readonly-sql-server-mcp-for-ai-assistants]], [[explanation-mcp-context-tax-tool-schema-tokens]]
