---
title: How to Give Your AI Agent Scoped Azure Access with the Azure MCP Server
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: DZone AI/ML
source_url: https://dzone.com/articles/supercharging-ai-agents-with-mcp
date: 2026-12-09
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# How to Give Your AI Agent Scoped Azure Access with the Azure MCP Server

LLMs have two systemic gaps when operating on cloud infrastructure: a **fixed knowledge cutoff** (blind to real-time state) and an **"air-gap" limitation** (no secure way to touch external systems). The ad-hoc answer — letting agents run raw CLI commands in a terminal — is fragile. The [Azure MCP Server](https://github.com/Azure/azure-mcp) closes the gap with a structured, governable interface: it exposes **40+ Azure services and 170+ tools** (Container Apps, AKS, Storage, Resource Groups, Terraform best-practices checks) through the Model Context Protocol.

This howto covers the MCP architecture in one page, then walks through three local configuration modes and the VS Code integration.

## Why an MCP server beats raw CLI execution

| Raw terminal access | Azure MCP Server |
|---|---|
| Agent parses messy unstructured stdout | Returns rich semantic JSON data blocks to the LLM |
| Full account permissions by default | Read-only mode or a selected subset of tools |
| No confirmation gate | Protocol requires explicit user confirmation before mutative/sensitive tool calls |

The governance point is the load-bearing one: you can configure the server so an agent *cannot* delete production infrastructure, and every sensitive action still asks for human sign-off.

## MCP architecture in 60 seconds

![Diagram 1 — howto-azure-mcp-server-scoped-agent-access](howto-azure-mcp-server-scoped-agent-access-excalidraw-1.svg)

The handshake is structured rather than free-form: (1) the client connects and queries capabilities; (2) the server returns a schema of its tools; (3) when the LLM needs external data, the host requests a specific tool execution; (4) the server runs locally and returns semantic JSON.

## Step 1 — Pick your configuration mode

All three modes run the server locally over `stdio` transport. Choose by ecosystem:

**NuGet / .NET teams** (`dnx` fetches and starts the server dynamically):

```json
{
  "mcpServers": {
    "Azure MCP Server": {
      "command": "dnx",
      "args": [
        "Azure.Mcp",
        "--source",
        "https://api.nuget.org/v3/index.json",
        "--yes",
        "--",
        "azmcp",
        "server",
        "start"
      ],
      "type": "stdio"
    }
  }
}
```

**Node.js / TypeScript teams** (`npx` with the npm package):

```json
{
  "mcpServers": {
    "azure-mcp-server": {
      "command": "npx",
      "args": ["-y", "@azure/mcp@3.0.3", "server", "start"]
    }
  }
}
```

> ⚠️ Pin the version: `@azure/mcp@latest` has resolved to 4.0 preview builds on npm — let `@latest` into an agent config only deliberately.

**Docker / isolated environments** (requires a local `.env` with Azure Service Principal credentials):

```json
{
  "mcpServers": {
    "Azure MCP Server": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm",
        "--env-file", "/full/path/to/.env",
        "mcr.microsoft.com/azure-sdk/azure-mcp:latest"
      ]
    }
  }
}
```

## Step 2 — Install the VS Code extension and verify

1. Search for and install the **Azure MCP Server** extension from the VS Code marketplace.
2. Open the Command Palette (`Cmd+Shift+P` / `Ctrl+Shift+P`) and run the extension's commands to confirm the server is active.

## Step 3 — Scope tool access (the governance step)

Open the integrated AI chat window, select the **Tools** icon, and toggle individual tools on/off. Typical posture: keep read operations enabled, disable write/mutative operations for day-to-day work. This is where "scoped access" becomes real — the agent literally cannot call a tool you have switched off.

## Step 4 — Use it

With the server connected, natural-language requests map to Azure tool calls:
- *"Are there any inactive containers running in my resource group?"* → AKS/Container Apps inspection tools.
- *"Upload our local config file to blob storage."* → Storage upload tool (with confirmation).

Two production patterns worth copying:
1. **AKS incident triage** — ask the agent to investigate crash-looping pods; it calls the relevant AKS tools, inspects logs, identifies the misconfiguration, and proposes a fix in seconds instead of dozens of manual diagnostic commands.
2. **Terraform/compliance audit** — point the agent at your IaC directory; because the server incorporates Azure Terraform best practices, it cross-references configs against live Resource Groups and flags compliance violations or drift before deployment.

## What changed in 3.0 (stable 2026-10-12) — verified Dec 2026

The DZone article predates **Azure MCP Server 3.0** (stable October 12, 2026; 4.0 in beta as of December). Key deltas that affect this howto:

- **The repo moved**: `Azure/azure-mcp` is archived — the server now lives in **`microsoft/mcp`** as `Azure.Mcp.Server`. The npm wrapper still ships as `@azure/mcp`, but beware: the npm `latest` tag has pointed at **4.0.0-beta builds** at times — **pin an explicit version** (e.g. `@azure/mcp@3.0.3`) in agent configs instead of trusting `@latest`.
- **Tool surface grew well past the original "40+ services / 170+ tools"**: new 3.0 namespaces include Azure Backup (`azurebackup`), Resiliency (`resiliency`), **SRE Agent (`sreagent`, 55 commands)**, Azure Terraform (`azureterraform` — AzureRM/AzAPI docs, Verified Modules, `aztfexport`, `conftest` validation), Optimization (cost recommendations ranked by estimated annual savings), Advisor, Cosmos DB, IoT Hub/IoT Operations, Insights, Compute, App Service, Monitor, Managed Lustre.
- **Secure-by-default resource creation** (new resources only, existing ones untouched on upgrade): Storage accounts with Shared Key auth disabled; Event Hubs namespaces with local auth disabled; Recovery Services vaults with public networking disabled; NFS shares with `RootSquash` + encryption in transit. Anti-SSRF endpoint validation across data/control planes; `--tool` filtering now matches exposed names exactly.
- **Governance upgrades relevant to scoping**: `--learn` flag explores commands without executing anything; `operationPlane` metadata (data/control/both/NA) on `tools list`; `--disable-proxy-tools`; read-only mode now also excludes ACS email/SMS send; `advisor recommendation apply` returns IaC rules **rather than touching live resources** — approval flow preserved.
- **Breaking changes to budget for when upgrading from 2.0**: `azmcp resilience` → `azmcp resiliency` (also `resilience_*` → `resiliency_*` tool-name filters); server settings move under `MicrosoftMcp` in `appsettings.json` and namespaces `Azure.Mcp.Core.*` → `Microsoft.Mcp.Core.*`; unknown tool parameters are now hard errors; MySQL/PostgreSQL query tools are classified destructive/non-read-only (use least-privilege DB creds); VM/VMSS creation requires explicit `--image` (default size `Standard_D2s_v5`); structured output is opt-in via `--structured-output-mode duplicated|compact`; server uses stateless MCP protocol `2026-07-28` (clients on `2025-11-25` keep negotiated backward compat).

## Pitfalls

- **Credentials scope = blast radius.** The server inherits whatever identity you authenticate with (Service Principal in `.env`, `az login` context). Use a least-privilege SP for agent workloads — the MCP layer scopes *tools*, but not Azure RBAC underneath them.
- **Read-only mode is a configuration, not a guarantee** — verify which tools are actually enabled after each config change (Step 3), especially when switching between environments.
- **Mutative actions still prompt.** The confirmation gate protects you from accidental deletes, but it also means fully unattended automation of write operations is out of scope for this setup.

## References

- [DZone — Supercharging AI Agents with Azure Context Using MCP](https://dzone.com/articles/supercharging-ai-agents-with-mcp) (original source)
- [Azure MCP Server 3.0 stable release — Azure SDK Blog (Oct 2026)](https://devblogs.microsoft.com/azure-sdk/azure-mcp-server-3-0-stable-release/)
- [Azure.Mcp.Server CHANGELOG (microsoft/mcp)](https://github.com/microsoft/mcp/blob/main/servers/Azure.Mcp.Server/CHANGELOG.md)
- [microsoft/mcp — current server repository](https://github.com/microsoft/mcp) (former `Azure/azure-mcp` repo is archived)
- [What is the Azure MCP Server? — Microsoft Learn overview](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/overview)
- [Quickstart: Integrate Azure MCP Server with GitHub Copilot CLI](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/how-to/github-copilot-cli) (alternative client integration)
- Related KB notes: [[Tool Descriptions Are the Contract]] and [[How to Map HTTP API Parameters into MCP Tool Schemas]] — tool design principles that apply when you extend beyond Azure's built-in tools.
