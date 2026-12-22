---
title: 'Reveal Only What Is Needed: A Consent Gateway for Sharing Financial Data with
  AI Agents'
diataxis: How-to Guide
domain: security-privacy
topic: llm-privacy
source: arXiv
source_url: https://arxiv.org/abs/2612.31188
date: '2026-12-22'
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- how-to
---
# Reveal Only What Is Needed: A Consent Gateway for Sharing Financial Data with AI Agents

**Author:** Sabiyur Rahman Abdul Sathar. **arXiv:** 2612.31188 (cs.CR, cs.CY), submitted 2026-12-18.

## Goal

Let an AI agent answer an open-finance question without giving it every transaction in the user's bank account. The proposed design is a **consent gateway on the data provider's side**—a bank, aggregator, or fintech—implemented as a Model Context Protocol (MCP) server. It shares only data relevant to the question and only at the detail level allowed by the user's consent.

## How-to: build a provider-side consent gateway

1. **Define the question and consent policy.** Map the agent's request to a minimum necessary dataset and a privacy level chosen by the user.
2. **Expose provider-controlled tools.** Put the MCP server at the bank/aggregator/fintech boundary, so the agent cannot bypass the policy by asking for raw API responses.
3. **Apply the privacy level before returning data:**
   - **L1 — full detail:** a few original records;
   - **L3 — categorized rows:** month, category, and amount, with merchant names and exact dates removed;
   - **L5 — totals only:** aggregate figures, with no transaction rows.
4. **Compute common results inside the trusted boundary.** Perform filtering, aggregation, and other shared computations at the provider rather than sending the underlying records to the agent.
5. **Audit indirect disclosure.** Test whether the agent can reconstruct withheld values through other tools, questions, or side channels; tool-level filtering alone is not enough.

## Evaluation and Results

The paper compares the gateway with a **Raw API** baseline using two LLM agents (DeepSeek V4.1 Flash: 3,360 runs; Kimi K3: 840 runs), **20 synthetic customers**, and **12 tasks**.

- Even at **L1**, the gateway completed more tasks than Raw API (**97.6% vs. 94.2%**), revealed no identity or contact details, and exposed about half as many merchant names.
- At **L3**, no merchant names or exact dates reached the agent, while task completion was **64.2%**.
- At **L5**, no transaction rows were released and task completion was **26.5%**.
- Task success depended more on the privacy policy than on the model, and the agents found **two indirect routes** to withheld values.

## Relevance to Our Domain

This is a concrete pattern for MCP gateways, open banking, and financial-data minimization. It complements the KB's MCP authorization and agent-security notes by focusing on **data exposure at the provider boundary**, not only authentication or step-up authorization. The synthetic evaluation is a useful design baseline, but the indirect-route findings are a warning to test inference channels explicitly. The paper archives the prototype, synthetic bank, profiles, and run records at **https://doi.org/10.5281/zenodo.25072335** (repository `sabiyur/financial-consent-gateway`, release `v1.0.1-paper`).

## References

- Paper: https://arxiv.org/abs/2612.31188
- Full text: https://arxiv.org/html/2612.31188v1
- PDF: https://arxiv.org/pdf/2612.31188
- Archived artifacts: https://doi.org/10.5281/zenodo.25072335
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.31188
