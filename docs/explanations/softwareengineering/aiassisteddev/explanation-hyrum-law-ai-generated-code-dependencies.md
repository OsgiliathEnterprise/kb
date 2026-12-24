---
title: 'Hyrum''s Law for AI-Generated Code: Make Inferred Behavior Explicit'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: TheNewStack
source_url: https://thenewstack.io/inferred-behavior-ai-authored-code/
date: '2026-12-24'
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Hyrum's Law for AI-Generated Code: Make Inferred Behavior Explicit

AI coding agents fill specification gaps with their own decisions. Those decisions become dependencies when users, tests, or operational tools rely on them.

## Specified versus inferred behavior

A behavior is **specified** when it is captured in a way that preserves it, ideally with a test. A behavior is **inferred** when the model fills a gap. Asking for a behavior in a prompt does not make it specified: the next regeneration can infer it differently.

Hyrum's law says that, with enough API users, every observable behavior will be depended on by somebody. AI-generated systems create many such behaviors, including user-interface placement, time-zone handling, validation rules, and log formats.

## Ratify, override, or cede

- **Ratify:** capture the model's inferred behavior as a specification.
- **Override:** capture a different behavior as the specification.
- **Cede:** remove a specification only after checking that no consumer depends on the behavior.

A ratification must be written where changes will encounter it. The article ranks a test as the strongest mechanism, a requirements document or agent instruction file as the next best option, and a code comment or decision record as the weakest because agents can overlook it.

For example, a test may pin the exact format of an internal log. Monitoring dashboards can parse that format, so removing the test without checking consumers can silently break them. Conversely, a model can be asked to review login tests and propose a more secure specification, but a person should approve the change before regeneration.

## Practical rule

Log significant inferred choices during agent work, review them, and turn the ones users will care about into tests or durable specifications. Leave only genuinely unimportant behavior inferred.

## References

- [The New Stack: Hyrum's law — When AI coding choices become dependencies](https://thenewstack.io/inferred-behavior-ai-authored-code/)
