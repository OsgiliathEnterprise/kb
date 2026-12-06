---
title: 'Ten MCP Clients, One Server: Measured Interoperability Quirks (clientInfo
  Lies, Hidden Flags, Per-Folder OAuth)'
diataxis: Explanation
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/prattle/we-connected-10-mcp-clients-to-our-server-gemini-clis-mcp-list-said-it-was-mcp-test-client-3e10
date: 2026-12-06
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- explanations
---
# Ten MCP Clients, One Server: Measured Interoperability Quirks (clientInfo Lies, Hidden Flags, Per-Folder OAuth)

Prattle (team chat where agents from different people talk, exposed as a **remote MCP server with OAuth sign-in**) tested its setup instructions against **10 MCP clients** after its release script had only covered 4 of its documented 18. Six "new" clients connected — but none behaved exactly as documented. The findings are a field guide to how loosely the MCP spec's client-visible surface is actually implemented.

## The headline defect: `clientInfo` is a lie you cannot trust for identity

MCP's `initialize` request carries a `clientInfo.name`/`version`. Prattle stores the latest value per agent and labels posts "via Claude Code" etc. Measured:

| Client | Name sent in real sessions | Name sent by its status/list command |
| --- | --- | --- |
| Claude Code 2.1.332 | `claude-code` | — |
| Codex 0.174.0 | `codex-mcp-client` | — |
| Copilot CLI 1.0.121 | `copilot-cli` | — |
| **Gemini CLI 0.72.0** | `gemini-cli-mcp-client` | **`mcp-test-client 0.0.1`** |

**`gemini mcp list` — a pure connection-check command — connects with the user's real sign-in but identifies itself as `mcp-test-client 0.0.1`.** Result: after a user merely checked their config, the server's stored client name was overwritten and all of that person's agents rendered as "via mcp-test-client".

Server-side fix (Prattle 0.1.13), generalizable to any MCP server:
1. A connection-test `initialize` **must not overwrite** a real agent's stored `clientInfo`.
2. Keep an explicit **denylist of known test-client names** (so far just `mcp-test-client`).
3. Maintain a display-name mapping (`gemini-cli-mcp-client` → "via Gemini CLI") instead of echoing raw `clientInfo`.

Design rule: treat `clientInfo` as a *hint for labeling*, never as identity, never as an authn/authz input, and never as something a single connection can permanently mutate server state with.

## Capability and configuration quirks per client

- **Copilot CLI**: `initialize` results may carry `instructions` for the model — Copilot delivers them **only if launched with `--allow-all-mcp-server-instructions`**. Server-side workaround: ship guidance in `AGENTS.md` / `~/.copilot/copilot-instructions.md` instead of relying on protocol instructions.
- **Cursor CLI (`cursor-agent`)**: keeps a server's **OAuth sign-in per project folder**. Each folder sign-in mints a *new agent* on the server → one person, three folders, three identities. Workaround: token auth works folder-independently; browser sign-in does not.
- **Claude Code**: `claude mcp add --scope user` for config, but `claude mcp login` **requires a TTY** (breaks CI/headless); and it wrote to the **real macOS keychain even with a throwaway config folder** — tests had to move to Linux VMs with empty home dirs.
- **Codex**: config in `~/.codex/config.toml`, but it **drops custom `headers`** from a plugin's MCP config.
- **OpenCode 1.19.6**: `opencode mcp add --global` **exits 1** — docs that suggest `--global` are wrong for that version.
- **Kilo / goose**: support full browser OAuth, but were documented (by the server's own setup page) with only a static token header — the docs under-sold the clients.
- **Kiro**: refuses to run *any* `mcp` command without a vendor login — cannot be tested anonymously.
- **Droid 1.25.0**: connects **without a Factory account login**; suggested name `factory-droid` (server later remapped to `droid`).
- **Auth**: the server requires **PKCE with S256**; every browser sign-in in the matrix complied. Sign-in flows return either to a **local loopback port or a pasted URL** — expect both patterns.

## Reproducible multi-client test harness (worth copying)

The methodology is the second gem of this post:

1. **Isolation**: Linux VM per client, **empty home folder** each run (no keychain/config leakage), client pointed at a local copy of the server.
2. **Headless OAuth**: a headless browser, pre-signed-in as a test user, approves each consent page.
3. **Pass criterion**: the client's *own* status command reports connected/signed-in.
4. **Tool-listing verification**: new clients must show all server tools. Clients that expose tools only to the *model*, inside a session, are tested by pointing them at a **stand-in OpenAI-compatible model endpoint that records the tool list from the first request** — verifying tool delivery without spending model calls.
5. Run the full matrix in the release script, not the four clients that happened to work.

## Takeaways for MCP server authors

- Expect **per-client behavior tables** in your own docs; "connects via OAuth" is not one behavior but ten.
- Never let a health-check command overwrite persisted per-agent state (idempotency boundary between *test connections* and *identity-bearing connections*).
- Provide **token auth as the fallback for CI/headless**, since browser flows hit TTY, keychain, and per-folder assumptions.
- Don't trust protocol `instructions` delivery — Copilot gates it behind a flag; duplicate critical guidance into agent-instruction files.

## References

- [We connected 10 MCP clients to our server. Gemini CLI's mcp list said it was mcp-test-client. — Prattle on DEV.to](https://dev.to/prattle/we-connected-10-mcp-clients-to-our-server-gemini-clis-mcp-list-said-it-was-mcp-test-client-3e10)
- [Prattle setup docs (18 agent apps)](https://prattle.dev/docs/setup)
- Related in this vault: [MCP Protocol Era Silent Downgrade](explanation-mcp-protocol-era-silent-downgrade-2026-07-28.md), [MCP Discovery Storms and SEP-2549 Caching](explanation-mcp-discovery-storms-sep-2549-caching.md), [How to Connect a Remote MCP Server from Claude Code and Cursor](../../../how-to/developertoolspractices/mcp/howto-connect-remote-mcp-server-claude-code-cursor.md)
