---
title: Chronological Waterfall Credit-Card Payment Allocation
diataxis: Example
domain: system-design
topic: Payments
source: DEV.to Tech News
source_url: https://dev.to/devanshu_patil/oldest-bill-first-the-chronological-waterfall-engine-that-allocates-credit-card-payments-1345
date: 2026-12-22
keywords:
- knowledge-base
- Payments
- system-design
- examples
---
# Chronological Waterfall Credit-Card Payment Allocation

## Worked example

The article's example has a $400 September statement, a $600 October statement, $200 of current unbilled purchases, and a $500 payment:

1. Apply $400 to the oldest unpaid statement; it becomes `FULLY_PAID`.
2. Apply the remaining $100 to the next statement; it becomes `PARTIALLY_PAID` with $500 remaining.
3. Leave the $200 unbilled balance unchanged because the payment is exhausted.

The priority model is: oldest `UNPAID` or `PARTIALLY_PAID` statement by due date, then subsequent statements, then current unbilled purchases, and finally any excess as a credit balance. Historical purchases remain immutable; only payment tracking such as the statement's settled/remaining amount changes.

## Regulatory caveat

This chronological order is the article's FinLedger implementation model, **not a universal banking-law rule**. In the US, Regulation Z § 1026.53 generally requires a payment above the required minimum periodic payment for an open-end, not home-secured consumer credit plan to be allocated first to the balance with the highest APR, then to other balances in descending APR order, subject to the regulation's exceptions. Issuer terms and other jurisdictions can differ. Use the worked example to understand the algorithm, not as payment-policy or legal guidance.

![Chronological waterfall allocation](chronological-waterfall-payment.svg)

## Executable Python example

Use decimal arithmetic for money and make the state transition explicit. This is an implementation of the article's model, not a universal banking-law rule.

```python
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class Statement:
    id: str
    due_date: date
    remaining: Decimal
    status: str = "UNPAID"


def allocate(statements, unbilled, payment):
    remaining = Decimal(str(payment))
    unbilled = Decimal(str(unbilled))
    if remaining < 0 or unbilled < 0:
        raise ValueError("payment and unbilled balance must be non-negative")

    allocations = []
    eligible = sorted(
        (s for s in statements if s.status in {"UNPAID", "PARTIALLY_PAID"}),
        key=lambda s: s.due_date,
    )

    for statement in eligible:
        if remaining <= 0:
            break
        applied = min(remaining, statement.remaining)
        statement.remaining -= applied
        remaining -= applied
        statement.status = (
            "FULLY_PAID" if statement.remaining == 0 else "PARTIALLY_PAID"
        )
        allocations.append({"statement": statement.id, "amount": applied})

    # Only funds left after all statement dues reach current purchases.
    unbilled_applied = min(remaining, unbilled)
    unbilled -= unbilled_applied
    remaining -= unbilled_applied

    return {
        "allocations": allocations,
        "unbilled_remaining": unbilled,
        "credit_balance": remaining,
    }


statements = [
    Statement("2026-09", date(2026, 9, 30), Decimal("400")),
    Statement("2026-10", date(2026, 10, 31), Decimal("600")),
]
result = allocate(statements, Decimal("200"), Decimal("500"))

assert [a["amount"] for a in result["allocations"]] == [Decimal("400"), Decimal("100")]
assert statements[0].status == "FULLY_PAID"
assert statements[1].remaining == Decimal("500")
assert result["unbilled_remaining"] == Decimal("200")
assert result["credit_balance"] == Decimal("0")
```

The assertions above reproduce the article's $500 example. In production, wrap allocation and statement updates in one transaction, make retries idempotent, and lock the statement rows in a deterministic order. The extracted article mentions commit `0ec7eb9` but does not provide a primary legal source for its priority rules; confirm issuer and jurisdiction-specific requirements before using this as a payment policy.

## References

- [Original article: Oldest Bill First — The Chronological Waterfall Engine](https://dev.to/devanshu_patil/oldest-bill-first-the-chronological-waterfall-engine-that-allocates-credit-card-payments-1345)
- [CFPB — Regulation Z § 1026.53, Allocation of payments](https://www.consumerfinance.gov/rules-policy/regulations/1026/53/)
