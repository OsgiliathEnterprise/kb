---
title: Implement architecture fitness functions with negative tests and shrink-only
  baselines
diataxis: How-to Guide
domain: system-design
topic: Fitness-Functions
source: DEV.to Tech News
source_url: https://dev.to/mzworthington/fitness-functions-the-tools-489c
date: '2026-12-27'
keywords:
- knowledge-base
- Fitness-Functions
- system-design
- how-to
---
# Implement architecture fitness functions with negative tests and shrink-only baselines

An architecture fitness function is an automated check that protects a decision already recorded in an ADR. The tool-specific procedure below adds rollout and baseline safety to the KB's general fitness-function pattern.

## Procedure

1. **Write the decision first.** State the architectural property in one sentence and link it to an ADR. If the decision is not yet explicit, write the ADR before choosing a tool.
2. **Choose a rule and a tool that can inspect it.** Typical choices are ArchUnit for Java, import-linter for Python, and dependency-cruiser for JavaScript/TypeScript. Start with no dependency cycles, inward layer dependencies, public module APIs, or forbidden SDK/ORM imports.
3. **Prove that the rule can fail.** Add a deliberate violating fixture, run the check, and confirm that it fails with a message naming the decision. A package pattern that matches nothing can otherwise produce a permanently green rule.
4. **Run in report-only mode first.** Publish violations by rule, module, and time before allowing the check to fail the build.
5. **Freeze existing debt without allowing the register to grow.** For dependency-cruiser, the documented commands are:

   ```sh
   dependency-cruiser src --baseline
   dependency-cruiser src --ignore-known
   dependency-cruiser src --baseline --baseline-mode shrink-only
   ```

   The default `--baseline-mode full` rewrites the baseline from the current run and can absorb new violations. `shrink-only` removes fixed violations but does not add new ones; `--ignore-known` suppresses listed violations so new ones remain visible.
6. **Protect tool-specific stores.** The article recommends committing ArchUnit's `archunit_store`, disabling store creation in CI, and allowing creation only for a controlled local bootstrap. For import-linter, it distinguishes `ignored_imports` for debt from `allowed_imports` for an intended design. Treat these as source guidance and verify the exact version in your project.
7. **Make deviations explicit.** Scope an exception to the affected module or package, link it to an ADR, and require an owner or expiry. Do not use a lasting baseline entry to hide a design change.
8. **Put consumer contracts on the deployment seam.** Consumers publish Pacts, providers verify relevant consumer versions, and the broker answers deployment compatibility questions before release.

## Verification checklist

- A negative fixture makes the rule fail and the message identifies the ADR.
- Existing violations are frozen; a new violation fails CI.
- The baseline cannot grow through an ordinary pull request.
- CI cannot silently recreate a missing ArchUnit violation store.
- Every exclusion references an ADR, owner, or expiry.

## Related KB notes

- How to Design Architecture Fitness Functions
- How to Govern Layered Architecture with ArchUnit
- Build a consumer-driven contract pipeline

## References

- [DEV.to: Fitness Functions: the Tools](https://dev.to/mzworthington/fitness-functions-the-tools-489c)
- [dependency-cruiser CLI documentation](https://github.com/sverweij/dependency-cruiser/blob/main/doc/cli.md)
- [dependency-cruiser options reference](https://github.com/sverweij/dependency-cruiser/blob/main/doc/options-reference.md)
- [ArchUnit user guide](https://www.archunit.org/userguide/html/000_Index.html)
