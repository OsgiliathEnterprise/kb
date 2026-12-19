---
title: The EU Cyber Resilience Act and OEM-Based Smart Devices - Why Top-Level SBOMs
  Are Not Enough
diataxis: Explanation
domain: security-privacy
topic: supply-chain
source: 'arXiv: The EU Cyber Resilience Act and OEM-Based Smart Devices - Why Top-Level
  SBOMs (arXiv:2612.14705)'
source_url: https://arxiv.org/abs/2612.14705
date: 2026-12-14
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

## Regulatory Timeline & Legal Basis (reference)
- **CRA entered into force 10 Dec 2024**; phased application: Chapter IV (conformity assessment bodies) since **11 Jun 2026**; **Art. 14 reporting since 11 Sep 2026** — early warning within **24 h** of an actively exploited vulnerability; most other provisions incl. **Art. 13 manufacturer obligations from 11 Dec 2027**. Under Art. 69 transitional rules, products placed before that date are caught only by substantial modification — **except Art. 14 reporting, which applies to them too**.
- **Who is the manufacturer**: Art. 3(13) — whoever has a product designed/developed/manufactured and sells it under its own name or trademark. Art. 21 — an importer or distributor **becomes** the manufacturer when selling under its own brand or making a substantial modification. Obligations (Arts. 13–14: risk assessment, documentation, vulnerability handling, updates, reporting) stay with the own-brand vendor even when development is fully outsourced.
- **SBOM minimum**: Annex I Part II(1) requires an SBOM in a commonly used, machine-readable format covering "at the very least the **top-level dependencies**" — no explicit transitive graph. The SBOM is technical documentation (Art. 31 / Annex VII); market surveillance may request it (Annex VII pt. 8), but there is **no general publication duty**. Art. 13(6) creates an upstream hand-off: vulnerabilities found in integrated components must be reported to the component's manufacturer/maintainer — separate from Art. 14 regulatory reporting.
- **Concrete SBOM specs beyond the CRA text**: BSI **TR-03183 Part 2** (required data fields: creator, timestamp, component name/version/filename, dependencies, licences, hashes; recursive dependency resolution) and Part 3 (vulnerability reports/notifications); **ENISA Technical Advisory on SBOM**; formats **SPDX 3.0** (standardised as ISO/IEC 5962:2026) and **CycloneDX 1.7** (ECMA-424 2nd ed.); horizontal **EN 40000** series. Presumption of conformity (Art. 27) only once a harmonised standard's reference is published in the Official Journal.

## SBOM Quality — Three Dimensions (paper's framework, detail)
An SBOM is the output of a tool+process; its existence guarantees nothing. The paper's quality framework:
1. **Completeness** — all relevant components and dependencies listed? Evidence: build records, supplier SBOM, firmware analysis.
2. **Currency** — does the inventory match the product release actually shipped? Evidence: firmware version, hash, release manifest.
3. **Reliability** — are names, versions, relationships correct and evidence-supported? Evidence: package metadata, binary analysis, supporting records.
Each dimension can fail independently (a complete SBOM of an old release; a current SBOM missing embedded libraries). A minimum OEM SBOM guarantees **none** of them.

## Vulnerability Assessment — Four Dimensions (paper's framework, detail)
Even a good SBOM does not tell you whether the product is affected by a given CVE:
1. The component must be **present in the release**; 2. the **vulnerable code** must actually be part of the product; 3. an attacker must be able to **exploit** the weakness under real conditions; 4. only reliable evidence of **actual exploitation** matters for the Art. 14 reporting duty. Version-vs-database scanners address only dimension 1 — hence the flood of irrelevant findings.

**Paper's operational recommendations**: contract a per-release SBOM from the supplier **in advance**, plus structured affect/not-affected statements in **VEX or CSAF** format; where supplier information is incomplete, run own technical checks (firmware inspection, composition analysis) — to meet the 24 h Art. 14 deadline you need this information *before* disclosure, not after.

## Practical Contract Clauses (white-label OEM practice)
- The SBOM is a **contracted deliverable from the OEM**, not an internal artifact — you cannot generate it from your own build pipeline. Specify in the contract: format (CycloneDX/SPDX), update cadence (**per release / firmware version bump**), depth (**transitive, not direct-only** — a direct-only SBOM can miss most of the risk surface), and refresh triggers.
- The SBOM **bears your brand** even though you didn't author components: per-component due-diligence records must be your own decisions and risk acceptances, not copies of OEM declarations.
- Hardware-only ODM scenarios split into a supplier hardware BOM and **your** software SBOM for shipped firmware; monitoring duties must follow that split.

## Relevance to Our Domain
For DevSecOps / vulnerability-management and supply-chain practice under the EU CRA: if you white-label OEM smart devices, plan for a supplier-information gap now — contractual SBOM requirements should exceed the CRA minimum (versioned components + evidence-backed vulnerability statements), and internal firmware-level verification capacity is the fallback. Pairs with our existing supply-chain notes on nth-party trust chains and quantized-LLM supply-chain verifiability.

## References
- Paper: https://arxiv.org/abs/2612.14705 (HTML full text: https://arxiv.org/html/2612.14705v1)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14705
- CRA responsibility/SBOM roles overview: https://cyber-regulation.com/article/who-is-responsible-for-vulnerabilities-and-sboms-under-the-cyber-resilience-act
- White-label/OEM manufacturer analysis: https://craevidence.com/cra-compliance/supply-chain/white-label-oem
- BSI TR-03183-2 (SBOM data fields): https://www.bsi.bund.de/SharedDocs/Downloads/EN/BSI/Publications/TechGuidelines/TR03183/BSI-TR-03183-2_v2_1_0.pdf
