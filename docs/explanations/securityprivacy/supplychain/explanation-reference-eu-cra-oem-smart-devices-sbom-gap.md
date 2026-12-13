---
title: The EU Cyber Resilience Act and OEM-Based Smart Devices - Why Top-Level SBOMs
  Are Not Enough
diataxis: Explanation
domain: security-privacy
topic: supply-chain
source: 'arXiv: The EU Cyber Resilience Act and OEM-Based Smart Devices - Why Top-Level
  SBOMs (arXiv:2612.14705)'
source_url: https://arxiv.org/abs/2612.14705
date: 2026-12-10
keywords:
- knowledge-base
- supply-chain
- security-privacy
- explanations
---
# The EU Cyber Resilience Act and OEM-Based Smart Devices — Why Top-Level SBOMs Are Not Enough

## Overview
Mandl & Knauer (arXiv:2612.14705, submitted 2026-12-09) examine a specific and very common CRA compliance trap: European companies that buy smart devices from non-EU **OEMs** and resell them under their own brand. Under the Cyber Resilience Act, the reseller **is the manufacturer** — even though the OEM develops and maintains the product — so the "manufacturer" must meet cybersecurity obligations while depending entirely on supplier-provided technical information.

## Problem
A Software Bill of Materials (SBOM) is the key artifact for discharging those obligations, but the paper argues (with regulatory analysis plus empirical studies on SBOM generation, firmware composition, and vulnerability detection) that the **legally required minimum SBOM coverage is not sufficient for reliable vulnerability assessment**. The result is an information gap between what the brand-holder must prove and what the OEM is obliged to disclose.

## Conceptual Frameworks (reference material)
The paper derives two complementary frameworks:
1. **SBOM quality in three dimensions** — capturing completeness/fidelity of the component inventory.
2. **Product-specific vulnerability assessment in four dimensions** — structuring what must be checked beyond the inventory.

Actionable conclusions:
- Inventory must be **versioned at component level** — top-level SBOMs naming only the product or unbundled large blobs are insufficient.
- **Vulnerability statements must be backed by evidence**, not just asserted by suppliers.
- Where supplier information is insufficient, the brand-holder must run **additional technical checks** itself (firmware inspection, composition analysis).

## Relevance to Our Domain
For DevSecOps / vulnerability-management and supply-chain practice under the EU CRA: if you white-label OEM smart devices, plan for a supplier-information gap now — contractual SBOM requirements should exceed the CRA minimum (versioned components + evidence-backed vulnerability statements), and internal firmware-level verification capacity is the fallback. Pairs with our existing supply-chain notes on nth-party trust chains and quantized-LLM supply-chain verifiability.

## References
- Paper: https://arxiv.org/abs/2612.14705
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14705
