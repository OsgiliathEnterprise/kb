---
title: Implement deterministic S0–S3 outbound routing for factory RFQ data
diataxis: How-to Guide
domain: security-privacy
topic: data-governance
source: DEV.to Tech News
source_url: https://dev.to/zhizaofde/factory-ai-data-sovereignty-s0-s3-physical-isolation-shadow-ai-leak-prevention-balance-sheet-3hml
date: '2026-12-27'
keywords:
- knowledge-base
- data-governance
- security-privacy
- how-to
---
# Implement deterministic S0–S3 outbound routing for factory RFQ data

The source article proposes a four-tier classification for manufacturing data and a code-level gate before any payload reaches a public website or external language model. The important security property is that classification and field stripping happen in code; a prompt saying “never reveal prices” is not an enforcement boundary.

## Tier model

- **S0 — public:** sanitized capability information with no client identifiers or prices; suitable for public web and buyer-facing AI discovery.
- **S1 — channel:** authenticated customer/channel material; the article's matrix permits external self-service lookup, while its code gate allows S0/S1 for `external_llm`.
- **S2 — internal:** internal checklists, review notes, and operational context; keep on-premise with role-based access.
- **S3 — restricted:** supplier floor prices, recipes, labor rates, and blacklists; keep in an air-gapped/on-premise vault with export audit logging.

## Implement the outbound gate

The article's zero-dependency Python sketch uses a frozen `FieldRecord` and returns both the allowed payload and the blocked fields:

```python
from dataclasses import dataclass

BLOCKED_EXTERNAL_TIERS = {"S3"}
ALWAYS_STRIP_FIELDS = {
    "unit_cost_floor",
    "supplier_name",
    "customer_nda_id",
    "die_recipe",
}

@dataclass(frozen=True)
class FieldRecord:
    field_name: str
    security_level: str  # S0, S1, S2, S3
    value: str

def build_outbound_payload(
    records: list[FieldRecord], target: str
) -> tuple[dict, list[str]]:
    allowed = {}
    blocked = []
    for rec in records:
        if (
            rec.field_name in ALWAYS_STRIP_FIELDS
            or rec.security_level in BLOCKED_EXTERNAL_TIERS
        ):
            blocked.append(f"{rec.field_name}:{rec.security_level}")
            continue
        if target == "public_web" and rec.security_level != "S0":
            blocked.append(f"{rec.field_name}:{rec.security_level}")
            continue
        if target == "external_llm" and rec.security_level not in {"S0", "S1"}:
            blocked.append(f"{rec.field_name}:{rec.security_level}")
            continue
        allowed[rec.field_name] = rec.value
    return allowed, blocked
```

A sample execution with S0 alloy data, S1 setup guidance, S2 defect data, and S3 floor pricing produced:

```text
public_web   allowed=[alloy]
external_llm allowed=[alloy, setup_guide]
```

In both cases the S3 floor price and S2 defect data were blocked.

## Rollout procedure

1. Assign every RFQ field a security tier at ingestion; do not rely on manual reclassification for every request.
2. Put `build_outbound_payload` immediately before the outbound HTTP/model call.
3. Keep S3 calculations and storage on plant-owned infrastructure, with full-table export audit logs.
4. Test `public_web` and `external_llm` separately, including S1, S2, and S3 negative cases.
5. Log blocked field names and tiers so a blocked request is observable without exposing the restricted value.
6. Treat the article's accounting and regulatory statements as requiring qualified legal, finance, and accounting review.

The code is an illustrative routing gate, not a complete data-loss-prevention system. It does not replace authentication, authorization, network isolation, or audit controls.

![S0–S3 routing and outbound gate](factory-s0-s3-routing.svg)

## References

- [Original DEV.to article — Factory AI Data Sovereignty: S0–S3 Physical Isolation](https://dev.to/zhizaofde/factory-ai-data-sovereignty-s0-s3-physical-isolation-shadow-ai-leak-prevention-balance-sheet-3hml)
- [Source article's canonical architecture pillar](https://zhizaofde.com/en/articles/enterprise-knowledge-base-architecture-for-manufacturing/)
