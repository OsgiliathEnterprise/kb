---
title: 'Connecting Claude Code to Slack in Late 2026: Claude Tag vs Slack MCP Plugin
  Setup'
diataxis: How-to Guide
domain: AI-LLM
topic: Dev-Environments
source: DEV.to Tech News
source_url: https://dev.to/alook_ai/how-to-connect-claude-code-to-slack-with-the-slack-mcp-plugin-1dph
date: 2026-12-17
keywords:
- knowledge-base
- Dev-Environments
- AI-LLM
- how-to
---
# Connecting Claude Code to Slack in Late 2026: Claude Tag vs Slack MCP Plugin Setup

Anthropic **retired the original "Claude Code in Slack" integration**, splitting Slack workflows by *where the work starts*. This note captures the decision matrix and the exact setup paths for the two current options, plus the failure modes that cost people hours.

## Step 0 — Pick the right connection

| Your task | Use | Where the work runs |
|---|---|---|
| Team asks Claude to code from a Slack thread | **Claude Tag** | Org-managed **cloud sandbox** (Team/Enterprise plans only) |
| Local Claude Code session needs to read/post Slack | **Slack MCP plugin** | Your existing local session |
| Reach an agent on your own machine *from* Slack | Third-party bridge | Depends on the bridge (no native support) |
| Search Slack from a Claude chat | Slack **connector** (Claude app) | Claude app, connector enabled |

Key constraints that surprise people:

- **Neither option lets Slack trigger a local Claude Code session.** Slack MCP is strictly *pull-based* — teammates' replies never push into a running session; Claude must re-fetch the thread each time. (Claude Code Channels research preview adds event push for Telegram/Discord/iMessage — **not Slack**.)
- **Pro/Max/Ultra plans cannot use Claude Tag at all.** Individual users get cloud sessions, Projects, or Remote Control (start Claude Code locally, steer from web/mobile).
- Claude Tag excludes orgs with **Zero Data Retention, customer-managed encryption, or HIPAA** configurations.

## Path A — Claude Tag (org-admin setup, ~6 steps)

Requires a **Claude organization Owner** + a **Slack workspace admin** together (pairing code expires in **15 minutes**). Team plans need a funded balance.

1. Claude Owner: `claude.ai/admin-settings/claude-tag` → **Start setup** → open the linked Slack app listing.
2. Slack admin installs the app, invites `@Claude` to a **single-workspace channel without guests**, posts `@Claude connect` alone → generates a pairing code; Owner enters it within 15 min (regenerate with `@Claude connect` if it expires).
3. Optional GitHub link: needs **both** GitHub org owner and Claude org Owner roles.
4. Fund usage if prompted, pick a launch channel, click **Launch Claude Tag**. Owners grant connections/repos; channel managers can grant repos to their own channel.
5. Verify: ask Claude to summarize the week's decisions (threaded reply with model footer = OK). Then `@Claude what can you access from this channel?`
6. Verify repos: `@Claude list the open pull requests in your-org/your-repo and who each one is waiting on`, then a small bug fix + diff review.

**Troubleshooting:**

- *"Routines aren't enabled"* → Organization settings → Capabilities → Remote sessions → **Routines**.
- *"Claude isn't on in this channel yet"* → click **Launch Claude Tag** in settings.
- *No reply* → Claude Tag settings → Claude's access → Channels; guests are ignored by default until enabled.
- *Repo errors* → check GitHub org link **and** the channel-level repository grant.

**Security note:** channel runs use **organization credentials**, not personal logins — anyone in an enabled channel can make Claude act on connected repos. A HN commenter warns against exposing GitHub access in public channels; Claude also **follows active threads and may reply unprompted**. Set spend limits and access rules before adding `@Claude` to busy rooms. Local `~/.claude` settings, shell env, and local MCP servers **never** enter the Tag sandbox (per-thread sandboxes: same thread continues, new thread = fresh sandbox).

## Path B — Slack MCP plugin (local session)

Needs Claude Code + **admin approval for Slack MCP**. Slack lists the plugin in two marketplaces — install from **one only** (prefer Slack's; the Anthropic one lags on updates):

```text
/plugin marketplace add slackapi/slack-skills-plugin
/plugin install slack@slack
```

Then: load the plugin when prompted → **Slack OAuth sign-in** → select workspace → test read access by asking Claude to find an accessible thread (verify against Slack itself) before allowing posts.

- Duplicate installs are the top connection failure: run `claude plugin list`; remove the official copy with `/plugin uninstall slack@claude-plugins-official` before installing `slack@slack`.
- Enable auto-updates: `/plugin` → **Marketplaces** → **slack**.
- Direct MCP setup (without the plugin) requires a **registered Slack app identity**, because Slack's MCP server lacks dynamic client registration — the plugin exists to absorb exactly this config burden.

## Decision guidance

- Coding work should **stay inside Slack** for the team → Claude Tag (or Slack Code channels for multi-agent review rooms).
- Need your **laptop's context** (local repos, MCP servers) while consulting Slack → Slack MCP plugin.
- Need Slack → local agent triggering → you must run and **audit a third-party bridge** (who can send prompts? what local paths does it reach? who holds credentials/uptime?) — one user built a **Mac mini Slack listener** for this on a personal Max plan.
- Old per-user repo/tool connections from the retired integration **do not carry over**; see Anthropic's migration guide.

## References

- [Original guide: Claude Code Slack integration (Alook)](https://alook.ai/blog/claude-code-slack-integration)
- [Claude Tag user guide (fix bugs use case)](https://claude.com/docs/claude-tag/users/use-cases/fix-bugs)
- [Claude Tag admin setup overview](https://claude.com/docs/claude-tag/admins/setup-overview)
- [Migrate from the earlier Claude Code in Slack integration](https://claude.com/docs/claude-tag/admins/migrate-from-earlier)
- [Slack skills plugin docs](https://docs.slack.dev/ai/slack-skills-plugin/)
- [Claude Code Remote Control docs](https://code.claude.com/docs/en/remote-control)
- [Claude Slack connector docs](https://claude.com/docs/connectors/slack)
