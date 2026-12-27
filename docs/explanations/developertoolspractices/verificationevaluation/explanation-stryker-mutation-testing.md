---
title: 'Stryker Mutation Testing: Killed and Surviving Mutants'
diataxis: Explanation
domain: developer-tools-practices
topic: verification-evaluation
source: HackerNews
source_url: https://stryker-mutator.io/docs/
date: '2026-12-27'
keywords:
- knowledge-base
- verification-evaluation
- developer-tools-practices
- explanations
---
# Stryker Mutation Testing: Killed and Surviving Mutants

Mutation testing evaluates whether a test suite detects deliberate changes to production code. Stryker inserts **mutants** into the source, runs the tests for each mutant, and classifies the result:

- **Killed:** at least one test fails, so the suite detects that change.
- **Survived:** all tests pass despite the change, indicating a possible verification gap.

This is different from line coverage. Coverage can show that code executed; mutation testing shows whether execution actually checks the behavior.

![Mutation testing flow from source code to killed and surviving mutants](stryker-mutation-flow.svg)

## Concrete example

For this JavaScript guard:

```js
function isUserOldEnough(user) {
  return user.age >= 18;
}
```

The documentation shows mutants including `user.age > 18`, `user.age < 18`, `return false`, and `return true`. Each mutant is applied one at a time and the tests are run again.

The clear-text report identifies the file, line, mutator, original expression, and modified expression. A surviving `RemoveConditionals` mutant that changes the guard to `return true` suggests looking for a missing test around the age boundary. A survivor is evidence to investigate, not automatic proof that a test is missing.

## Why it complements coverage

A test can execute every line without asserting the correct result. Mutation testing makes that weakness visible: if a changed comparison, guard, return value, or conditional still passes, the suite may not protect the behavior. The mutation score is therefore a diagnostic signal, not a substitute for reviewing important contracts and boundary cases.

## References

- [Stryker documentation: What is mutation testing?](https://stryker-mutator.io/docs/)
- [Stryker worked example](https://stryker-mutator.io/docs/General/example/)
