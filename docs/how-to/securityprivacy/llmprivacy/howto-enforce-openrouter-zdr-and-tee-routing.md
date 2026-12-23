---
title: Enforce ZDR and TEE-Only Routing on OpenRouter
diataxis: How-to Guide
domain: security-privacy
topic: llm-privacy
source: TheNewStack
source_url: https://thenewstack.io/openrouter-canary-tokens-zdr/
date: 2026-12-22
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- how-to
---
# Enforce ZDR and TEE-Only Routing on OpenRouter

Use this procedure when an application must keep inference requests on Zero Data Retention (ZDR) endpoints or force a supported model into a trusted execution environment (TEE). The routing controls are separate from OpenRouter's provider-side canary tests, fingerprinting, and audits.

## 1. Choose the assurance level

| Control | What it provides | Important limitation |
|---|---|---|
| Standard ZDR | A provider commitment not to retain prompts or responses after processing, plus canary and fingerprinting checks | A canary cannot prove that data was deleted if nobody later accesses it |
| Verified ZDR | Standard ZDR plus a quarterly independent audit or a passed Stripe vendor security assessment | Audits inspect provider systems; they do not make the router's plaintext view disappear |
| TEE endpoint | Hardware-isolated inference where the provider's host, network, and staff handle ciphertext rather than the prompt | OpenRouter still receives the request in plaintext before sealing it for the enclave |

OpenRouter announced four provider classifications: Provisional, Safety Retention, Standard ZDR, and Verified ZDR. Provisional providers are excluded from default routing and require explicit opt-in. The timing differs by source: OpenRouter's December 21 announcements say Verified ZDR and TEE routing are starting that day, while The New Stack's December 22 article says the four classifications start Thursday (December 24). Verify the current rollout in OpenRouter's settings and endpoint list rather than relying on one date.

The official Verified ZDR definition also requires prompts, completions, images, files, and tool inputs/outputs to stay out of persistent storage and logs, and not be used for training, evaluation, fine-tuning, or human review. Content in memory or caches may live only as long as needed to serve the request; allowed exceptions must be listed with their retention period.

## 2. Require ZDR for an individual request

Set `provider.zdr` to `true` in the request's provider preferences:

```json
{
  "model": "deepseek/deepseek-v4.1-flash",
  "messages": [{ "role": "user", "content": "Hello" }],
  "provider": { "zdr": true }
}
```

ZDR can also be enforced at account, API-key guardrail, or model-group scope. The request-level flag works as an **OR** with those settings: it can strengthen a request but cannot disable account-wide enforcement.

For strict privacy requirements, review the current [OpenRouter ZDR documentation](https://openrouter.ai/docs/guides/features/zdr), because ZDR is not an absolute prohibition on every copy:

- Safety Retention endpoints may be allowed unless the privacy settings select **ZDR only**. Safety Retention permits abuse-prevention retention without permitting training.
- The documentation describes CSAM screening and legally required preservation as exceptions to no routine storage. CSAM screening applies to **all inference, including ZDR traffic**; flagged content may be retained for human review, reporting, and legal preservation. OpenRouter's announcement describes a one-year preservation requirement for material reported under 18 U.S.C. § 2258A, not general retention of every flagged item.
- If Safety Retention has not been explicitly configured, OpenRouter says self-serve accounts allow it while enterprise accounts use ZDR only. Google and all-other-model Safety Retention choices are separate, and a guardrail can only be stricter than the account setting.
- Implicit in-memory caching is allowed under OpenRouter's current policy.
- ZDR routing controls do not govern every plugin or server tool. Web Search and Web Fetch using the Firecrawl engine are rejected when ZDR is enforced.

## 3. Restrict routing to Verified ZDR endpoints

1. Open the [OpenRouter privacy settings](https://openrouter.ai/settings/privacy).
2. Enable Verified ZDR or select **Verified ZDR only** when that option is available.
3. Confirm that the intended model still has an eligible endpoint; a stricter pool can make some models unavailable.

Existing ZDR users remain on Standard and Verified ZDR unless they opt into the narrower Verified-only pool. New or unverified providers are excluded from default routing.

## 4. Force TEE-only inference

1. Check that the model has a TEE variant in the [TEE model catalog](https://openrouter.ai/models?variant=tee).
2. Append `:tee` to a supported model slug, or keep the ordinary slug and set `provider.tee` to `true`.

For example:

```bash
curl https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "deepseek/deepseek-v4.1-flash-1017:tee",
    "messages": [{"role": "user", "content": "Hello"}]
  }'
```

The equivalent provider preference is:

```json
{
  "model": "deepseek/deepseek-v4.1-flash-1017",
  "messages": [{ "role": "user", "content": "Hello" }],
  "provider": { "tee": true }
}
```

TEE means **TEE or nothing**. If no attested TEE endpoint is available, the request fails with a 404 instead of falling back to a regular endpoint.

## 5. Validate the security boundary

- Use a non-sensitive test prompt and confirm that an unavailable TEE variant fails closed.
- Inspect the provider's retention, training, subprocessor, audit, and penetration-test fields before sending sensitive data.
- Treat canaries and fingerprinting as provider-side monitoring. They can detect later use of bait credentials or anomalous routing, cache, timing, and model-serving behavior; they are not customer-configurable privacy controls.
- Do not describe `:tee` as end-to-end encryption. OpenRouter can read the plaintext request before it encrypts the request to the attested enclave.
- Remember that an attestation proves which software is running, not that the serving stack is correct.
- OpenRouter says it continuously rechecks attestations and stops endpoints that fail from receiving `:tee` traffic. TEE is separate from and sits on top of ZDR; most frontier closed models do not yet run in TEEs, so ZDR remains the control for those models.

![OpenRouter ZDR, TEE, and provider-assurance boundaries](openrouter-zdr-tee-assurance.svg)

## References

- [The New Stack: Inference providers were caught exposing user prompts, so OpenRouter is planting canary credentials](https://thenewstack.io/openrouter-canary-tokens-zdr/) — original RSS article
- [OpenRouter: Securing the inference supply chain](https://openrouter.ai/blog/announcements/securing-the-inference-supply-chain/)
- [OpenRouter: Provider canary testing](https://openrouter.ai/blog/announcements/provider-canary-testing/)
- [OpenRouter: Encrypted inference with TEE endpoints](https://openrouter.ai/blog/announcements/tee-encrypted-inference/)
- [OpenRouter: Provider security transparency](https://openrouter.ai/blog/announcements/provider-security-transparency/)
- [OpenRouter: Zero Data Retention documentation](https://openrouter.ai/docs/guides/features/zdr)
- [OpenRouter: Introducing Verified ZDR](https://openrouter.ai/blog/announcements/verified-zdr/)
- [Dragos: AI Supply Chain Security — What Canary Tokens Found](https://www.dragos.com/blog/ai-supply-chain-security-canary-tokens)
- [OpenRouter: CSAM Screening Across OpenRouter](https://openrouter.ai/blog/announcements/csam-screening/)
- [OpenRouter: public ZDR endpoint list API](https://openrouter.ai/api/v1/endpoints/zdr)

## Related

- [[explanation-openrouter-zdr-inference-provider-incidents]] — the November provider incidents and initial incident response
