---
title: 'Agent-generated CI regression checks: enforce invariants, then measure coverage'
diataxis: Explanation
domain: software-development
topic: testing
source: TheNewStack
source_url: https://thenewstack.io/claude-generated-ci-checks/
date: '2026-12-29'
keywords:
- knowledge-base
- testing
- software-development
- explanations
---
# Agent-generated CI regression checks: enforce invariants, then measure coverage

The reusable pattern is to mine historical bug reports and turn recurring failure modes into simple lint, type, or structural checks that run in CI on every merge request. A static check enforces the invariant without adding an inference call to every request. The agent proposes the check; the CI system remains the enforcement mechanism.

![Historical bugs to enforced CI checks](explanation-agent-ci-regression-checks.svg)

Boris Cherny's reported experiment asked an agent to find checks that would have prevented 90% of past bugs. He said it reached **30–40%** on the Claude Code codebase after working overnight. The article does not disclose the bug count, measurement method, or whether Anthropic adopted the checks, so that percentage is a source-reported estimate rather than an independent result.

## Concrete enforcement example: Semgrep

A 2020 Semgrep case addressed sensitive values leaking through SQLAlchemy engine logging. The rule matched a `db.String` column whose name contained `token`, `key`, `email`, or `secret`, and recommended `db.ObfuscatedString` instead:

```yaml
rules:
  - id: obfuscate-sensitive-string-columns
    patterns:
      - pattern: |
          $COLUMN = db.Column(db.String, ...)
      - metavariable-regex:
          metavariable: $COLUMN
          regex: '.*(?<![A-Za-z])(token|key|email|secret)(?![A-RT-Za-rt-z]).*'
    message: |
      '$COLUMN' may expose sensitive information in logs and exceptions. Use
      'db.ObfuscatedString' instead of 'db.String'.
    severity: WARNING
```

The rule was deployed through a managed Semgrep policy and run by GitHub Actions on every merge request. The important design choice is the combination of a precise pattern, a useful remediation message, and continuous CI enforcement.

OpenAI's harness-engineering report describes a related pattern: custom linters and structural tests enforce architectural layer boundaries, structured logging, and schema/type naming conventions. Instructions for correcting violations are embedded in linter error messages so coding agents can fix them before submitting a pull request.

## How to evaluate generated checks

Do not accept a coverage percentage without a test protocol. For each candidate check, verify that a known historical regression triggers it and that legitimate changes do not produce false positives. Then measure misses on new code and monitor rule churn. A check that only recognizes the historical example is not evidence that it will catch a new regression.

## References

- [TheNewStack: Claude-generated CI checks](https://thenewstack.io/claude-generated-ci-checks/)
- [Semgrep: Fixing leaky logs and ensuring the bug does not return](https://semgrep.dev/blog/2020/fixing-leaky-logs-how-to-find-a-bug-and-ensure-it-never-returns/)
- [OpenAI: Harness engineering](https://openai.com/index/harness-engineering/)
- [Boris Cherny's reported X post](https://x.com/bcherny/status/2136639215517786301)
- [Related KB note: Agent fault notes and regression trials](explanation-agent-fault-notes-trial.md)
