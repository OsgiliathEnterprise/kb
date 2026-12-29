---
title: Build an OpenAI-Compatible LLM Gateway with hikyaku
diataxis: How-to Guide
domain: backend-engineering
topic: app-server-architecture
source: DZone AI/ML
source_url: https://dzone.com/articles/build-llm-gateway-with-hikyaku
date: '2026-12-29'
keywords:
- knowledge-base
- app-server-architecture
- backend-engineering
- how-to
---
# Build an OpenAI-Compatible LLM Gateway with hikyaku

The article presents hikyaku as one OpenAI-compatible endpoint for several providers, with YAML routing, automatic model selection, static or AI-assisted rules, retries, and fallbacks. It requires hikyaku 1.6.1 or later.

This is related to, but broader than, the existing [[howto-hikyaku-message-relay]] note: that note covers message relay and replay, while this one covers an AI-model gateway with streaming.

![hikyaku routing and fallback flow](howto-hikyaku-llm-gateway.svg)

## Define providers and destinations

The article's specification uses environment-variable credentials and a private bearer key for the gateway:

```yaml
secrets:
  provider_api: ${PROVIDER_API_KEY}
  gateway_key: ${PROXY_KEY}

listen:
  address: :8080
  bearer_token_file: /etc/hikyaku/token

sources:
  - id: provider
    type: openai
    base_url: https://api.example.com/v1
    api_key: ${PROVIDER_API_KEY}
  - id: secondary
    type: openai
    base_url: https://secondary.example.com/v1
    api_key: ${SECONDARY_API_KEY}

defaults:
  timeout: 60s
  connect_timeout: 5s
  retries: 2

destinations:
  fast:
    provider: provider
    model: gpt-4o-mini
  smart:
    provider: provider
    model: gpt-4o
  backup:
    provider: secondary
    model: fallback-model

routes:
  - name: auto
    selection:
      type: ai
      min_confidence: 0.6
      on_low: smart
      static: fast
  - name: deterministic
    selection:
      type: static
      destination: fast
```

This YAML is a schema illustration adapted from the article; replace provider hostnames and model identifiers with values valid for your accounts. The article's complete example names actual providers and routing rules. Keep credentials outside source control.

## Validate, diagnose, and run

```bash
hikyaku validate -f gateway.yaml
hikyaku doctor -f gateway.yaml
hikyaku run -f gateway.yaml
```

The management listener is separate from the model endpoint; the article uses port 9090. `doctor` checks configuration and connectivity. The gateway exposes `/v1/models` and `/v1/chat/completions`, including streaming:

```bash
curl http://127.0.0.1:8080/v1/models \
  -H "Authorization: Bearer $PROXY_KEY"

curl http://127.0.0.1:8080/v1/chat/completions \
  -H "Authorization: Bearer $PROXY_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"auto","messages":[{"role":"user","content":"Summarize this incident"}]}'
```

Read provider errors and response metadata without printing bearer tokens. Test fallback when a provider times out or returns an error, and verify that `model` is rewritten to the selected destination's model.

## Operational checks

- Pin a tested version before rollout; the article reports that older 1.x builds behave differently.
- Exercise static, AI-selected, low-confidence, and fallback paths separately.
- Stream tokens to confirm that retries do not duplicate output after a partial response.
- Set realistic request, connect, and overall timeouts; a fallback after streaming has begun may not be safe.
- Protect `/v1/models`, metrics, and management endpoints independently.
- Preserve audit records with destination and model identity, not only the client-supplied `auto` value.

## References

- [DZone article](https://dzone.com/articles/build-llm-gateway-with-hikyaku)
- [RSS feed link](https://feeds.dzone.com/link/23558/17578355/build-llm-gateway-with-hikyaku)
- [Author's original hikyaku gateway article](https://xavidop.me/go/2026-11-13-llm-gateway-hikyaku-openai-compatible/)
- [Related KB note: resilient message relay](howto-hikyaku-message-relay.md)
