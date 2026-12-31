---
title: Integrate personal WeChat with ChatAPI, n8n, and Chatwoot
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/chatapisite/como-integrar-o-wechat-pessoal-de-fornecedores-chineses-ao-n8n-chatwoot-e-cursor-sem-wecom-2l7k
date: '2026-12-31'
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- how-to
---
# Integrate personal WeChat with ChatAPI, n8n, and Chatwoot

The article describes a third-party ChatAPI cloud session for personal WeChat accounts, exposing REST APIs, HMAC-SHA256-signed webhooks, and Remote MCP over OAuth 2.1. It targets supplier groups that use personal WeChat rather than WeCom.

![ChatAPI WeChat integration architecture](wechat-chatapi-integration.svg)

## n8n integration

Install the community node `n8n-nodes-chatapi-wechat` through **Settings → Community Nodes**. The trigger validates `X-ChatAPI-Signature` and `X-ChatAPI-Timestamp`, can restrict input to `@chatroom` groups, and can ignore the account's own messages to prevent loops. A workflow can translate and extract fields, then write to Odoo, Notion, or Slack with human approval before responding.

## Chatwoot bridge

The article's Node.js 18+ bridge can be started with:

```bash
git clone https://github.com/chatapi-site/chatapi-chatwoot-bridge.git
cd chatapi-chatwoot-bridge
cp .env.example .env
# Set CHATAPI_API_KEY, CHATAPI_ACCOUNT_ID, CHATWOOT_BASE_URL,
# CHATWOOT_API_TOKEN, and CHATWOOT_INBOX_ID in .env
docker compose up -d
```

Use `ALLOW_OUTBOUND=false` for an initial read-only mirror. The bridge is described as filtering Chatwoot private notes and prefixing group senders to avoid confusing senders.

## MCP and operating safeguards

The Remote MCP endpoint is `https://chatapi.site/mcp`; the article describes media retrieval for original images and PDFs up to 100 MB. Use a dedicated purchasing/test account, keep synchronization read-only, require human confirmation for outbound messages, and do not use personal WeChat for mass cold outreach.

These are third-party service claims and package instructions, not independently verified deployment tests. Check account terms, webhook secret handling, and repository code before connecting real supplier accounts.

## References

- [Original DEV.to article in Portuguese](https://dev.to/chatapisite/como-integrar-o-wechat-pessoal-de-fornecedores-chineses-ao-n8n-chatwoot-e-cursor-sem-wecom-2l7k)
- [n8n community node repository](https://github.com/chatapi-site/n8n-nodes-chatapi-wechat)
- [Chatwoot bridge repository](https://github.com/chatapi-site/chatapi-chatwoot-bridge)
- [WeChat MCP repository and workflow examples](https://github.com/chatapi-site/wechat-mcp)
