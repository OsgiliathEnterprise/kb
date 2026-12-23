---
title: Build a Zendesk and Salesforce Resolution Agent with Nango
diataxis: Tutorial
domain: ai-machine-learning
topic: agent-architecture
source: DEV.to Tech News
source_url: https://dev.to/mostafa_ibrahim_774fe947b/building-an-ai-agent-that-closes-zendesk-tickets-and-updates-salesforce-with-nango-a9g
date: 2026-12-22
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- tutorials
---
# Build a Zendesk and Salesforce Resolution Agent with Nango

This tutorial follows a support-resolution workflow in which an agent reads a Zendesk ticket and its linked Salesforce Case, then resolves both only when the customer confirms the fix. Nango handles OAuth connections, synchronization, and scoped tool execution; the application backend owns decisions and authorization.

![Nango resolution agent trust boundaries](nango-zendesk-salesforce-agent.svg)

## 1. Understand the trust boundaries

The important separation is:

- **Nango:** customer connection sessions, token storage and refresh, ticket/Case synchronization, signed change webhooks, and narrow API tools.
- **Application backend:** tenant selection, cursor-based ingestion, model loop, job queue, and the policy gate.
- **Agent session:** short-lived access to one customer's connections and only five permitted tools. The model does not receive OAuth tokens.

The write order is Salesforce Case first, then Zendesk ticket. Each successful write is recorded so a retry does not repeat it. There is no distributed transaction across the two systems.

## 2. Install and configure the demo

Use Node.js 22.13 or newer, a Nango account, Zendesk, a Salesforce Developer Edition org, a model-provider key, and a public tunnel for webhooks.

```bash
npm install -g nango
cd backend && npm install && cd ..
cd nango-integrations && npm install && cd ..
cp .env.example .env
```

In the Nango development environment, add the `zendesk` and `salesforce` integrations using instant setup and enable the Salesforce Cases catalog sync. Copy the Nango API key and webhook signing key into the environment files. In Zendesk, create a text field named `Salesforce Case ID` and record its numeric field ID.

Deploy only the required sync and narrow write tools:

```bash
cd nango-integrations
nango deploy dev zendesk/syncs/tickets.ts
nango deploy dev zendesk/tools/resolve-ticket.ts
nango deploy dev salesforce/tools/update-case.ts
cd ..
```

Expose the local backend and start it:

```bash
cloudflared tunnel --url http://localhost:3000
npm run dev
```

Set the tunnel URL as the Nango webhook primary URL and as `PUBLIC_URL`. Open `/connect.html` to authorize a demo customer's two accounts.

## 3. Run and test the workflow

```bash
npm run seed       # create linked demo tickets, Cases, and Accounts
npm run runs       # inspect decisions, steps, tokens, and duration
npm test           # offline signature, idempotency, decision, and recovery tests
npm run test:live  # live tool-boundary and tenant-isolation checks
```

A customer confirmation should produce a Case resolution followed by a Zendesk Solved state, internal note, and `ai-resolved` tag. A report that the problem persists, or a support statement without customer confirmation, should hold for a human.

## 4. Enforce the policy gate on every write

Before any write, verify that:

1. The conversation and live ticket have been read.
2. The target ticket, Case, and Account belong to the same tenant and are linked.
3. The Case is updated before the ticket.
4. The same write has not already completed.

The session permits only `get-ticket`, `get-ticket-comments`, `resolve-ticket`, `get-record`, and `update-case`. Deny raw proxy access and generic record update/delete tools. Derive the tenant from the authenticated application session, never from model output or an untrusted request field.

## Production limitations

The repository is a demo, not a finished multi-tenant service. Its tenants are hard-coded, its SQLite queue suits one backend process, and the two systems have no cross-system transaction. Nango's records cache is not a long-term database; the repository says payloads are pruned after 30 days without updates, and its minute-by-minute Zendesk sync can leave about two minutes of latency. Free-plan functions may pause every two weeks. Add human review for uncertain decisions, a shared queue for multiple workers, durable application state, and reconciliation for partial writes. In production, use a dedicated integration user because writes appear as the connected account.

The repository also suppresses loops from the agent's own ticket updates and deduplicates repeated ticket-change webhooks. Preserve those behaviors and their live tests when changing the sync or tool configuration.

## References

- [Original DEV.to tutorial](https://dev.to/mostafa_ibrahim_774fe947b/building-an-ai-agent-that-closes-zendesk-tickets-and-updates-salesforce-with-nango-a9g)
- [Implementation repository and setup documentation](https://github.com/mostafaibrahim18/nango-zendesk-salesforce-agent)
- [Nango documentation: external API operations and Tools](https://nango.dev/docs/getting-started/use-cases/actions)
