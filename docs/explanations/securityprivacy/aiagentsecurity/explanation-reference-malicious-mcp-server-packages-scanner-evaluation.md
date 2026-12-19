---
title: 'Characterizing Malicious MCP Server Packages: Observable Signals and Security
  Scanner'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Characterizing Malicious MCP Server Packages: Observable Signals and
  Security (arXiv:2612.16868)'
source_url: https://arxiv.org/abs/2612.16868
date: 2026-12-14
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Characterizing Malicious MCP Server Packages: Observable Signals and Security Scanner

## Overview
Empirical characterization of benign vs. malicious **Python MCP server packages**, plus the first comparative evaluation of how existing MCP security scanners interpret their signals. MCP servers connect LLM apps to external tools/data, exposing attack surface in both executable code **and model-visible metadata**.

## Corpus & Feature Measurement (lookup data)
| Parameter | Value |
|---|---|
| Labeled packages | **264** (130 benign, 134 malicious) |
| Observable features measured | **86** via **387 variables** |
| Signal sources | source code, program relations, security rules, metadata |
| Features meeting broad discrimination criteria | **21** |
| Robust across sensitivity analyses | **8** |
| Rare complementary indicators | **5** |

## Scanner Evaluation (three tools, four configurations)
| Scanner / config | Detection behavior |
|---|---|
| Evaluation coverage (all) | **77.65% – 96.97%** |
| Cisco MCP Scanner (source-code config) | **100% recall, 0% specificity** |
| MCP Shield | **3.05% recall** |
| Snyk Agent Scan | **71.76% recall, 25.97% specificity** |

Finding-level review: package-level alerts often fail to point at the actual attack indicator, goal, component, or execution sink.

## Key Conclusions
- Security-sensitive capabilities also occur in **benign** packages: statistical association or an isolated API match does **not** establish malicious intent.
- Recommended assessment practice: combine implementation-level **and** model-visible evidence, report coverage and uncertainty explicitly, treat scanner findings as **investigation signals, not proof of maliciousness**.

## How to Use This Note
Gate third-party MCP server installs with: two or more scanners (disagreement is informative) → manual review of the 8 robust feature classes → never auto-block/auto-trust on a single package-level alert.

## Relevance to Our Domain
Quantitative ground truth for our MCP supply-chain guidance (OWASP MCP Top 10, registry vetting): today's scanners cannot be a sole control.

## Scanner Detail & Evidence-Attribution Findings (enriched 2026-12-14)
Full detection table (evaluable subsets; unknowns excluded):

| Metric | Cisco-M (metadata, YARA) | Cisco-S (source, YARA) | MCP Shield | Snyk Agent Scan |
|---|---|---|---|---|
| Recall / Specificity | 25.40% / 91.58% | 100% / **0%** | 3.05% / 90.54% | 71.76% / 25.97% |
| Coverage | 83.71% | 96.97% | 77.65% | 78.79% |

Alert coverage ≠ attack recognition:
- Cisco-M flags 13/18 Backdoor PoCs but **0/18 Stealing** PoCs; MCP Shield flags essentially none (misses all six P2 PoCs that hide instructions in **parameter descriptions** — its detector only reads first-level parameter *names*).
- Snyk: of 104 Connor-PoC findings only **30.77% describe attack-related indicators**; 15/18 flagged reverse-shell PoCs got explanations about declared *flight-booking capabilities* while the real handler logic sat elsewhere. Restricting Snyk alerts to Prompt Injection flips precision 62.25%→100% but recall 71.76%→17.56% — verdicts hinge on risk-selection criteria.
- Cisco-S's 100% recall is textual collision: 99.71% of its 454,878 matches come from dependency paths, and one rule's `Run()` pattern matches legitimate `mcp.run()`.

## Validity Caveats
Malicious cohort is dominated by **constructed PoCs** (114 "Connor" PoCs from a source corpus); supplementary replication on 51 further packages is exploratory; submitted to CODASPY 2027 (not yet peer-reviewed). Treat headline discrimination numbers as benchmark-bound.


## References
- Paper: https://arxiv.org/abs/2612.16868 (submitted at CODASPY2027)
- Related in vault: `security-privacy/ai-agent-security/`, `security-privacy/supply-chain/`, `developer-tools-practices/mcp/`
