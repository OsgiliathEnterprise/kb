---
title: How to Manage a Bifrost AI Gateway from Claude via the MCP Server (/v1/mcp)
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/envitab/bifrost-mcp-server-managing-an-ai-gateway-using-claude-1ecn
date: 2026-12-15
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# How to Manage a Bifrost AI Gateway from Claude via the MCP Server (/v1/mcp)

## Goal

Let Claude (in Cursor or Claude Code) manage a Bifrost AI gateway from chat — creating virtual keys, reading logs, editing routing rules — instead of clicking through the dashboard or hand-writing curl calls against the management API. Requires Bifrost **v2.6.0+** with dashboard authentication enabled.

## How the Server Is Built (the reusable pattern)

Bifrost serves its own HTTP API as MCP tools on a separate endpoint, `/v1/mcp`. At startup it reads its own **OpenAPI spec** and generates **one tool per API operation**, named after the `operationId` (`getConfig`, `listVirtualKeys`, `createVirtualKey`, `createChatCompletion`). When the API gains an operation, the MCP server gains a tool automatically — no hand-maintained tool list to drift from the API.

Excluded from tool generation: login/session endpoints, streams and WebSockets (`/v1/realtime`), and binary downloads — a request/response tool cannot carry them. On open source, Enterprise-only operations are also missing.

Every tool call runs through the **same authentication and middleware as a direct API request**, so the agent is limited to what its credential allows. Three endpoints to keep straight:

| Endpoint | What it serves |
|---|---|
| `/v1/mcp` | Bifrost's own HTTP API as tools (this walkthrough) |
| `/mcp` | Tools of MCP servers connected *through* Bifrost, filtered per virtual key |
| `/v1/mcp/tool/execute` | Plain HTTP endpoint that runs one tool from those connected servers |

## Step 1: Enable the Server

Set the **Bifrost URL** (the address clients use to reach the gateway) in `Settings > Client Settings` and save. Include the base path: a gateway under `/bifrost` needs `https://bifrost.example.com/bifrost`, not just the host. Until this is set, `/v1/mcp` answers **503** — check this first if no tools show up.

Equivalent `config.json`:

```json
{
  "client": {
    "bifrost_url": "https://bifrost.example.com",
    "bifrost_mcp_allow_writes": true
  }
}
```

On Helm: `bifrost.client.bifrostUrl` and `bifrost.client.bifrostMcpAllowWrites` (writes default true; when disabled, **non-GET operations are removed from the tool list entirely** rather than erroring on call — an agent that can't see a tool can't be talked into trying it).

## Step 2: Connect Cursor

Add a remote server entry to `mcp.json` (keep it out of source control if it holds a real credential):

```json
{
  "mcpServers": {
    "bifrost": {
      "url": "https://bifrost.example.com/v1/mcp",
      "headers": {
        "Authorization": "Basic <base64 of admin:your-password>"
      }
    }
  }
}
```

Generate the Basic credential with `printf 'admin:your-password' | base64`. Locally the URL is `http://localhost:8080/v1/mcp`. The value after `Basic` is the base64 of `admin:your-password`. Then confirm in Cursor's MCP settings that the server shows connected with tools listed.

## Step 3: Connect Claude Code

```bash
claude mcp add --transport http bifrost https://bifrost.example.com/v1/mcp \
  --header "Authorization: Basic $(printf 'admin:your-password' | base64)"
```

## Step 4: Run Inference Tools Under a Virtual Key

To have an inference tool such as `createChatCompletion` run under a virtual key (with its budgets, rate limits, and routing), send the key in `x-bf-vk` **alongside** the management credential:

```bash
claude mcp add --transport http bifrost https://bifrost.example.com/v1/mcp \
  --header "Authorization: Basic $(printf 'admin:your-password' | base64)" \
  --header "x-bf-vk: sk-bf-your-virtual-key"
```

(In Cursor, add `"x-bf-vk": "sk-bf-your-virtual-key"` as one more entry under `headers`.)

## Step 5: Verify Every Change Independently

Connecting only proves tool listing — not that a change was saved or routed correctly. Pair each prompt with a separate check:

- Prompt: *"Create a virtual key called demo-team with a $10 monthly budget and 60 requests a minute, allowed only on Groq. Show the fields before creating it."* — Claude should propose a `createVirtualKey` call; **read the arguments before approving** and confirm all three constraints (budget, rate limit, provider restriction) are present.
- Then confirm the saved key via `listVirtualKeys` or in the dashboard.

## Security Notes

- On open-source Bifrost the agent effectively holds admin; consider a separate read-only instance for everyday log/audit queries, or toggle writes off per session.
- Bifrost Enterprise can issue each agent its own scoped API key with expiry, revocable at any time.

## Related Notes

- [How to Harden MCP Servers](../../securityprivacy/aiagentsecurity/howto-mcp-security-hardening.md)
- [Docker MCP Gateway: Advisory Patterns](../../../explanations/developertoolspractices/mcp/explanation-docker-mcp-gateway-advisory-patterns.md)

## References

- Original walkthrough: [Bifrost MCP Server: Managing an AI gateway using Claude](https://dev.to/envitab/bifrost-mcp-server-managing-an-ai-gateway-using-claude-1ecn)
- Official docs: [Bifrost MCP server documentation](https://docs.getbifrost.ai/features/bifrost-mcp-server)
- Launch post: [Introducing the Bifrost MCP server](https://www.getmaxim.ai/bifrost/blog/introducing-the-bifrost-mcp-server-manage-bifrost-from-your-coding-agent)
- Bifrost releases: [maximhq/bifrost on GitHub](https://github.com/maximhq/bifrost/releases)
