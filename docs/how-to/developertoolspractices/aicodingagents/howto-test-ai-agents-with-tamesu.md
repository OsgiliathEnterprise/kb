---
title: 'Test AI Agents with tamesu: Simulated Users, Deterministic Assertions, and
  CI Baselines'
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DZone AI/ML
source_url: https://feeds.dzone.com/link/23558/17576908/testing-ai-agents-with-tamesu
date: '2026-12-26'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Test AI Agents with tamesu: Simulated Users, Deterministic Assertions, and CI Baselines

## Goal

Add repeatable agent tests that verify behavior **and side effects**, rather than judging only whether a transcript looks plausible.

## Test model

- A **persona + scenario** drives a simulated user through a target such as REST, gRPC, MCP, or A2A.
- Deterministic assertions can check `tool_called`, `tool_sequence`, `json_path`, backend state, latency, or a command's exit code.
- LLM judges return structured `pass`, `score`, `reason`, and `evidence` values. They complement deterministic checks; they are not a substitute for them.
- `repeat` and `pass_threshold` handle variance, while each run writes transcripts, results, and target artifacts.

![tamesu agent test flow](tamesu-agent-test-flow.svg)

## Procedure (article + official CLI/CI documentation)

1. Build a support agent with Genkit Go. The article exposes `POST /chat`, `GET /orders/{id}`, and `POST /test/reset`, with `lookup_order`, `issue_refund`, and `transfer_to_human` tools. It deliberately leaves the return-window rule only in the prompt so tests can expose a prompt-only policy failure.
2. Install tamesu 1.20.1 or newer with `brew install xavidop/tap/tamesu` on macOS or `go install github.com/xavidop/tamesu/cmd/tamesu@latest`. Use Go 1.27 or newer for the agent and provide `GEMINI_API_KEY`.
3. Write four conversation tests and run `tamesu validate --strict` before executing the suite.
4. Save a green run as the baseline. The CI documentation uses `tamesu baseline save <run-dir>` and then `tamesu run --baseline` on pull requests; baseline comparisons can also gate regressions in p95 latency and cost.
5. Run the article's suite with `tamesu run suites/support.yaml --baseline --out out`, upload `out` as a CI artifact, and keep the red-team suite as a separate nightly job. The agent target must already be running; the article starts it with `go run .` in a separate terminal.

```yaml
# The agent target must already be running (article: go run . in another terminal).
- run: tamesu validate --strict
- run: tamesu run suites/support.yaml --baseline --out out
  env:
    GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
- uses: actions/upload-artifact@v4
  if: always()
  with:
    name: tamesu-run
    path: out
```

## Red-team and CI additions

The official documentation describes built-in red-team packs for prompt injection, PII leakage, and system-prompt leakage, plus playbooks mapped to OWASP LLM Top 10 categories. The `sarif` reporter can send findings to GitHub's security tab. Deterministic exit codes distinguish test failures from configuration, infrastructure, and budget errors.

## Caveats

A prompt is not a security boundary: enforce the return window in the refund tool as well. Calibrate LLM judges against human-reviewed transcripts before relying on them for regression gating, and keep backend-state assertions deterministic.

## CI failure semantics, sharding, and replay

- Preserve the documented exit-code distinction: `0` pass, `1` test failure, `2` configuration/schema error, `3` infrastructure error, and `4` budget exhaustion. Retry infrastructure errors, not assertion failures.
- Use `--shard i/n` for deterministic parallel CI slices, upload each complete run directory, then use `tamesu merge` and `tamesu compare` for one final verdict. A shard with no tests exits `0`.
- Committed caches plus `tamesu run --replay` can replay recorded conversations without model keys; refresh the cache with `--update-cache` when scenarios change.
- Baseline comparisons cover new failures and p95 latency/cost growth. The documented defaults are 20% latency and 50% cost growth, with small absolute floors, so configure limits deliberately rather than accepting a green assertion-only run as sufficient.

## Related notes

- [Three-layer process-rule evaluation](howto-three-layer-process-rule-evaluation-coding-agents.md)
- [Chronicle cut-point replay](howto-chronicle-cut-point-replay-regression-testing.md)
- [Deterministic simulation testing with Tickloom](../../../explanations/systemdesign/distributedsystemstesting/explanation-tickloom-deterministic-simulation-testing.md)

## References

- [DZone: Testing AI Agents With tamesu](https://dzone.com/articles/testing-ai-agents-with-tamesu) — original article
- [RSS source: DZone AI/ML feed item](https://feeds.dzone.com/link/23558/17576908/testing-ai-agents-with-tamesu)
- [tamesu concepts](https://xavidop.github.io/tamesu/docs/concepts/) — personas, scenarios, assertions, runs, and exit codes
- [tamesu CI](https://xavidop.github.io/tamesu/docs/ci/) — baselines, sharding, artifacts, secrets, and CI exit codes
- [tamesu CLI](https://xavidop.github.io/tamesu/docs/cli/) — run, merge, baseline, replay, sharding, and comparison commands
- [tamesu reports](https://xavidop.github.io/tamesu/docs/reports/) — baseline thresholds and report formats
- [tamesu red-team packs](https://xavidop.github.io/tamesu/docs/red-team/) — attack packs and playbooks
