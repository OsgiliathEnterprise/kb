---
title: 'Per-Agent Toolsets with Docker MCP Gateway: Profiles, Container Hardening,
  and Call Interceptors'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: DZone AI/ML
source_url: https://dzone.com/articles/docker-mcp-agent-toolsets
date: 2026-12-08
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Per-Agent Toolsets with Docker MCP Gateway: Profiles, Container Hardening, and Call Interceptors

How to give each AI agent its **own MCP toolset** using [Docker MCP Gateway](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway/): **profiles** decide which tools a client sees, **container settings** decide what a server container can access, and an **interceptor** decides whether a particular call proceeds. Three separate control planes — change the one that matches the decision you are making.

Validated against: Docker MCP Gateway **v0.44.3**, Engine 29.2.1, MCP Python SDK 1.26.0, example repo [docker-mcp-profiles-lab](https://github.com/ag-chirag/docker-mcp-profiles-lab) at commit `f673d82`. Note Docker Desktop's own Profiles UI (4.63+) is a separate Early-Access route.

## 1. What a profile controls

A profile is a named collection of server definitions + settings; the client selects it at gateway startup. Each client runs **its own gateway process** (stdio) — the shared resource is configuration, not a central daemon.

`profiles/backend.json` (note the **duplicated image reference** — update both when replacing the image):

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
          "name": "lab-backend",
          "title": "Lab backend tools",
          "type": "server",
          "image": "mcp-profiles-lab/backend:1",
          "description": "Deterministic backend tools built from this repository"
        }
      }
    }
  ]
}
```

Stabilise discovery by disabling dynamic management tools in `profiles/docker-config.json`, so a connected client cannot add servers or switch profiles at runtime:

```json
{ "features": { "dynamic-tools": "disabled" } }
```

CLI equivalents (enable the feature first with `docker mcp feature enable profiles`, or the `MCPWorkingSets` flag on Docker Desktop):

```bash
docker mcp profile tools production --disable-all github
docker mcp profile tools production --enable github.list_repos --enable github.search_code
docker mcp gateway run --profile production   # mutually exclusive with --servers / --enable-all-servers
```

Gotcha: OAuth credentials are an exception to profile isolation — they are **shared across all profiles**. Listing a tool in `tools` only makes it discoverable; argument-level checks need an interceptor (§4).

## 2. Setup and verification commands

```bash
git clone https://github.com/ag-chirag/docker-mcp-profiles-lab.git
cd docker-mcp-profiles-lab
git checkout --detach f673d820e0c9cbebe14c8364f16c82754dc1638e
python3.12 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.txt
.venv/bin/python scripts/setup.py   # builds images, imports profiles, starts local registry

.venv/bin/python clients/explore.py web       # sees only page_outline
.venv/bin/python clients/explore.py backend   # sees only order_summary, release_preview

docker compose run --rm -T toolkit profile list --format json
docker compose run --rm -T toolkit profile show lab_backend --format json
```

Use from Claude Code with the generated strict config:

```bash
claude --strict-mcp-config --mcp-config .local/claude.mcp.json
```

Cross-profile isolation is verifier-checked: calling a backend tool through the `web` profile **fails**.

## 3. Inspect what the tool container actually gets

The gateway holds the mounted **Docker socket** (substantial engine control → trusted code only); tool servers get neither the socket nor the checkout, run as a non-root user, and have resource limits. Verify, don't assume — hold a session open (`clients/explore.py backend --hold 30`) and inspect:

```bash
docker ps --filter label=io.github.mcp-profiles-lab.component=tool-server
docker inspect CONTAINER_ID --format '{{json .HostConfig}}'
docker inspect CONTAINER_ID --format '{{json .Config.User}}'   # expect "10001:10001"
```

| Field | Expected | Meaning |
| --- | --- | --- |
| `NanoCpus` | `1000000000` | 1 CPU quota |
| `Memory` | `268435456` | 256 MiB |
| `Privileged` | `false` | no privileged mode |

Caveat documented by the author: this does **not** deny outbound network or force a read-only filesystem.

## 4. Argument-level policy with an interceptor

Keep a tool discoverable while rejecting specific arguments. Wrapper flag: `--interceptor=before:exec:/lab/scripts/policy.sh` (`before` = pre-execution check; `exec` = runs inside the gateway container where the checkout is mounted at `/lab`). Flag grammar is `when:type:path` with `when ∈ {before, after}` and `type ∈ {exec, docker, http}`; the `exec` script runs via `/bin/sh -c` inside the gateway container.

`scripts/policy.sh` contract (per the v0.44.3 interceptor implementation): request JSON arrives on **stdin**; **empty stdout = allow**; an **MCP tool-result object on stdout replaces the call**; diagnostics must go to **stderr** (stdout output would replace the response):

```bash
set -eu
request=$(cat)
name=$(printf '%s' "$request" | jq -er '(.Params // .params).name | select(type == "string")')
environment=$(printf '%s' "$request" | jq -r '(.Params // .params).arguments.environment // ""')
if [ "$name" = "release_preview" ] && [ "$environment" = "production" ]; then
  printf '%s\n' 'policy: blocked production release preview' >&2
  printf '%s\n' '{"isError":true,"content":[{"type":"text","text":"Lab policy: production release previews require a separate approval."}]}'
else
  printf 'policy: allowed %s\n' "$name" >&2
fi
```

Limits: it rejects, it does not implement an approval workflow; anyone controlling the wrapper or Docker host can edit the policy.

## 5. Distribute profiles as OCI artifacts

Profiles travel through a container registry as OCI artifacts — configuration only; images, credentials, and the interceptor ship separately:

```bash
docker compose run --rm -T toolkit profile push lab_web localhost:5000/profiles/web:v1
docker compose run --rm -T teammate profile pull localhost:5000/profiles/web:v1
docker compose run --rm -T teammate profile show lab_web --format json
```

| Part | How another machine gets it |
| --- | --- |
| Server definitions + tool selection | Pull the profile artifact |
| Server programs/dependencies | Build from source or pull separately distributed images |
| Client connection + call policy | Install wrapper + interceptor with valid local paths |
| Credentials | Configure at destination — profiles do not include them |

For registry images, pin **digests** in both `image` and `snapshot.server.image` before pushing.

## Decision guide

| Decision | Control to change |
| --- | --- |
| Which tools a job sees | Profile |
| What resources/access a server container has | Container settings |
| Whether a call is allowed based on arguments | Interceptor |

**"The profile name alone establishes no access boundary"** — verify each control where it takes effect (`scripts/verify.py` checks tool lists, policy outcomes, container settings, cleanup, and profile sharing end to end).

## References

- [How to Give Each AI Agent Its Own Toolset With Docker MCP Gateway Profiles (DZone, Dec 2026)](https://dzone.com/articles/docker-mcp-agent-toolsets)
- [Example lab repository at pinned commit f673d82 (GitHub)](https://github.com/ag-chirag/docker-mcp-profiles-lab/tree/f673d820e0c9cbebe14c8364f16c82754dc1638e)
- [Docker MCP Gateway docs](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway/)
- [Docker — MCP profiles (official docs)](https://docs.docker.com/ai/mcp-catalog-and-toolkit/profiles/)
- [Docker — `docker mcp gateway run` flag reference](https://docs.docker.com/reference/cli/docker/mcp/gateway/run/)
- [docker/mcp-gateway — interceptor examples README](https://github.com/docker/mcp-gateway/blob/main/examples/interceptors/README.md)
- [docker/mcp-gateway — profiles docs](https://github.com/docker/mcp-gateway/blob/main/docs/profiles.md)
- [Interceptor implementation v0.44.3 (GitHub)](https://github.com/docker/mcp-gateway/blob/v0.44.3/pkg/interceptors/interceptors.go)

Related notes: [[howto-readonly-sql-server-mcp-for-ai-assistants]], [[explanation-mcp-context-tax-tool-schema-tokens]]
