---
title: Leveraging API Documentation for Constraint-Aware Fuzzing
diataxis: How-to Guide
domain: security-privacy
topic: fuzzing
source: 'arXiv: Leveraging API Documentation for Constraint-Aware Fuzzing (arXiv:2612.11345)'
source_url: https://arxiv.org/abs/2612.11345
date: 2026-12-07
keywords:
- knowledge-base
- fuzzing
- security-privacy
- how-to
---
# Leveraging API Documentation for Constraint-Aware Fuzzing

## Overview
DoGFuzz (Documentation-Guided Fuzzing) closes the gap between grammar-based fuzzers — which need accurate input specifications — and real libraries, whose APIs impose complex, *informally* documented input constraints. It uses an LLM to translate human-readable API documentation into machine-usable input constraints, then feeds those constraints to off-the-shelf grammar-based fuzzers.

## When to Use
When fuzzing a Python library (or similar API surface) and your grammar/constraint-aware fuzzer generates mostly invalid inputs because nobody wrote down — or maintain — the real input constraints (types, ranges, shapes, mutual exclusions).

## Procedure
1. **Collect the API's documentation** (docstrings, reference pages) — the informal spec is the input material; no code analysis or handwritten grammars.
2. **Prompt an LLM to extract input constraints** from that documentation: parameter types, valid value ranges/enum sets, inter-parameter dependencies — expressed as constraints a grammar-based fuzzer can consume.
3. **Generate grammars from the constraints** and plug them into an off-the-shelf grammar-based fuzzer (DoGFuzz does not replace the fuzzing engine; it repairs its input model).
4. **Measure validity before adopting**: track the share of generated inputs that are *valid* (accepted by the API without constraint errors) and the distinct-valid-input count; DoGFuzz's extracted constraints reach **69.3% precision / 70.7% recall**, yielding **11.1% more valid inputs** than plain grammar-based fuzzing and broader valid-input-space coverage than a direct LLM-generation baseline.
5. **Run and triage crashes** as usual — treat fuzzing of deep-learning APIs separately: on DL libraries DoGFuzz lifts pass rate from **46.5% (DocTer) to 70.3%** and improves ACETest's pass rate by **11.5 pp**, with increased code coverage.

## Measured Outcomes
- vs the LLM-based fuzzer Centaur: valid inputs for **243–252 of 264 APIs (vs 163)** and **10× more distinct valid inputs**.
- Scalability: across **2,048 APIs**, grammars generated for **99.8%** and valid inputs for **1,010 (49.3%)** with no manual tuning.
- Real bugs: crashes exposed in **25 PyTorch and TensorFlow APIs**, including a **previously unreported uninitialized-memory disclosure in TensorFlow**, fixed upstream with the authors' patch.

## Gotchas
- Documentation quality bounds constraint quality: silently undocumented constraints won't be extracted (recall ≈70%).
- Don't let the LLM generate raw inputs directly as the primary strategy — the paper shows constraint extraction feeding a *grammar fuzzer* explores more valid space than direct LLM input generation.

## References
- Paper: https://arxiv.org/abs/2612.11345
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11345
- Related: `security-privacy/fuzzing/how-to-autonomous-fuzzing-coding-agents-swe-fuzz.md`, `security-privacy/fuzzing/howto-build-asan-fuzz-harness-for-your-parser.md`
