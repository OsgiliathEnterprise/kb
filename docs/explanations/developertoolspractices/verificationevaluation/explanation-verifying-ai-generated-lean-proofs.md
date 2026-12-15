---
title: 'Independently Verifying AI-Generated Lean Proofs: The Alpöge–Anonymous–Claude
  Checks'
diataxis: Explanation
domain: developer-tools-practices
topic: verification-evaluation
source: HackerNews
source_url: https://math.mit.edu/~drew/alpoge-anon-claude/index.html
date: 2026-12-15
keywords:
- knowledge-base
- verification-evaluation
- developer-tools-practices
- explanations
---
# Independently Verifying AI-Generated Lean Proofs: The Alpöge–Anonymous–Claude Checks

On 12 December 2026, fifteen Lean projects claiming proofs of **41 published statements** of major number-theoretic conjectures (abc inequality, ERH, effective Mordell/Faltings, Bombieri–Lang, Szpiro, Zilber–Pink, ...) arrived from Alpöge, Anonymous, and Claude. Andrew Sutherland (MIT) ran an independent verification campaign — the resulting methodology is a reusable template for trusting *any* large AI-generated formal artifact.

## Scale of the artifact

- 15 projects, **100,327 modules and 14,577,554 lines of Lean**, layered on Mathlib.
- 14 source tarballs (225 MB) published exactly as received, with hashes.
- RFC 3161 timestamps taken on 13 December over the logs, inputs, and export hashes — so the check inputs themselves are non-repudiable.

## The verification methodology

The core problem: a checker can only certify what it re-derives. The pipeline therefore separates *what was claimed* from *what was proven*:

1. **Pinned statements**: the 41 targets are the exact Lean files published separately on 7 December (`statements_only.tar.gz`, sha256 `8320c39d8c43ba74…`). Verification compares project theorems against these pinned files, not against anything in the proof bundle itself — closing the "AI quietly restated the conjecture" loophole.
2. **Sandboxed builds**: each project is built in isolation, so nothing from outside the tarball influences acceptance.
3. **Statement comparison**: for every target, a theorem whose statement *is* the published statement (or its named parts) must exist. Bridges to Formal Conjectures statements were checked separately for abc and ERH.
4. **Axiom audit**: each accepted proof must depend only on **Lean's three standard axioms** (`propext`, `Classical.choice`, `Quot.sound`) — no custom axioms smuggled in via helper definitions.
5. **Multiple independent proof checkers**: Lean's kernel accepted everything; alternative checkers were run for defense-in-depth. Some checkers hit their own limits (step budgets, recursion depth, stack) on some targets without rejecting anything — a "checker gave up" result is recorded as such, distinct from "fail".

## Results

- **41 of 41 statements pass every completed check; none fails any check.**
- Every target: statement comparison passes, axiom dependency check passes, Lean kernel accepts.
- Several whole projects (07, 10, 12, 13, zeros, zilber-pink) passed *every* check with no checker reaching a limit.

## The boundary of the result

Sutherland is explicit: these checks show that **Lean accepts proofs of the published statements**. Whether the statements *say what is intended* — that the formalization captures the mathematical claim — is a separate question not settled by the campaign. This is the classic distinction between *machine-checked* and *human-audited specification*; with AI-generated proofs the specification-audit burden moves from proof-checking to statement-review, where humans still own the judgment.

## Transferable pattern for AI-generated formal artifacts

| Threat | Control used | Generalizes to |
| --- | --- | --- |
| Silent re-specification | pinned, separately published statements + hash | pin requirement/spec text outside the model output; hash it |
| Tainted build environment | sandboxed builds from published tarballs | hermetic CI builds from content-addressed inputs |
| Axiom smuggling | axiom-dependency audit to kernel's 3 standard axioms | dependency allowlists, provenance checks on generated code |
| Single-checker monoculture | several independent checkers + logs + RFC 3161 timestamps | multi-implementation validation, transparency logs |
| "Checker timed out" vs "rejected" | per-project status granularity | never conflate resource exhaustion with verification failure |

## References

- Verification campaign (results, logs, exports): [Verification of the Alpöge–Anonymous–Claude Lean proofs — MIT](https://math.mit.edu/~drew/alpoge-anon-claude/index.html)
- Published statements: [statements_only.tar.gz](https://alpo.ge/statements_only.tar.gz)
- Bridges to Formal Conjectures: [bridges page](https://math.mit.edu/~drew/alpoge-anon-claude/bridges/index.html)
- Related KB: `programming/lean/explanation-cfsg-lean-formalization-axiommath.md`, `AI-LLM/LLM-Beyond-Text/How-to-Verify-LLM-Mathematics-with-a-Computer-Algebra-System-and-Lean-Proofs.md`
