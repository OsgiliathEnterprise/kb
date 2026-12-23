---
title: Replit's agent swarms and formally verified billing ledger
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: TheNewStack
source_url: https://thenewstack.io/replit-billing-agent-swarms/
date: '2026-12-22'
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Replit's agent swarms and formally verified billing ledger

## Overview

Replit rebuilt its usage billing platform as **Bookie** and used two agent swarms with different jobs. The first optimized ledger writes against a production-like benchmark; the second translated the production Go debit loop into Lean and generated proofs that the optimized calculation followed the credit-allocation rules.

The key architectural lesson is that a correct final balance is not enough. A ledger can charge the wrong credits to individual calls while still leaving the same account total. Replit therefore paired behavioral benchmarks with a specification and a deterministic proof checker.

![Diagram 1 — explanation-replit-agent-swarms-verified-billing](explanation-replit-agent-swarms-verified-billing-excalidraw-1.svg)

## The benchmark hole

Replit's Slatebench simulated thousands of customer accounts using production spending patterns. Candidate changes were rejected if a database write failed, an independently calculated balance differed, or p99 latency consistently regressed.

That benchmark caught performance problems but missed a semantic error. With 15¢ in plan credits and $5 in top-up credits, two consecutive 10¢ calls can be allocated differently while leaving the same final balances. One allocation charges the 5¢ top-up debit to the first call; the other charges it to the second. Comparing only final balances accepts both, even though the per-call charges differ.

Randomized call-by-call comparison found more cases, but Replit wanted a proof covering every batch satisfying the assumptions.

## The verification pattern

1. Engineers wrote the credit-allocation rules as mathematical specifications.
2. A second agent swarm built **tolean**, which translates the production Go debit loop into Lean.
3. The swarm generated proofs that the translated code satisfied the specifications.
4. Lean checked each proof step.
5. CI regenerated the translation and rechecked the proofs whenever the Go code changed.

The proofs covered credit allocation within a batch: every charge was accounted for, credits were spent in the required order, and accepted batches produced the same final balances and individual debits as the one-at-a-time specification. Surrounding batch logic was modeled manually, while database tests covered concurrency and crash recovery. Replit also ran the old and new billing systems side by side during migration.

## Results and caveats

- Grouped writes reduced debit statements by **77%** and batch-write p99 latency by **74%**.
- End-to-end p99 improved by only about **5%** for that optimization because most delay occurred before the database write.
- p95 credit lookups on the Usage page became more than **40× faster**.
- Between August and November, monthly billing support tickets fell **45%**, and reports from customers who had paid but could not resume work fell **70%**.
- The Lean proof does not cover the entire billing system. Database behavior, concurrency, crash recovery, and rollout semantics still need explicit tests and operational controls.

## Related KB notes

- [Verification gap in agent-authored security PRs](explanation-verification-gap-agent-authored-security-prs.md) — the same broader rule: natural-language claims and aggregate benchmarks are not executable verification.
- [Lean Mean Tracing Machines](explanation-lean-mean-tracing-machines-ccf-agent-verification.md) — related use of Lean specifications and AI proof agents for continuous validation.
- [Verify the verifier](explanation-verify-the-verifier-llm-cross-check-uvm-scoreboard-escapes.md) — reminds us to validate the specification and translation assumptions as well as the generated proof.

## References

- [Replit's AI agents cut billing writes by 77%](https://thenewstack.io/replit-billing-agent-swarms/) — original RSS article
- [How we rebuilt our billing system and used agent swarms to check the math](https://frontier.replit.com/rebuilding-replit-billing/) — Replit engineering article
- [tolean on GitHub](https://github.com/shihangw/tolean)
- [Lean proof assistant](https://lean-lang.org/)
