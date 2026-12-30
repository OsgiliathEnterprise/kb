---
title: 'LLM Output Contract Tests: Token Budgets and Markdown Cleanup'
diataxis: Example
domain: ai-machine-learning
topic: agent-architecture
source: DEV.to Tech News
source_url: https://dev.to/tejas_verma_560fe16f42948/two-bugs-that-made-my-ai-answers-look-broken-1ed5
date: '2026-12-29'
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- examples
---
## Token-budget contract

The article describes truncated SnapExplain answers when reasoning tokens consume the same `max_tokens` allowance as the visible answer. A useful output contract is therefore:

```text
max_tokens >= reasoning_tokens + visible_answer_tokens
```

Log both counts, configure a timeout appropriate for longer reasoning, and treat an answer ending without the expected completion marker as a test failure rather than silently accepting it. The article's SnapExplain example raised `max_tokens` from 8,192 to 20,000 and raised the timeout to match. These symptoms and that fix are source-reported; no live model run was performed here.

## Markdown cleanup regression fixtures

The article compares two JavaScript cleanup functions:

```javascript
const oldClean = (text) => text.replace(/^[\s\n•*-]+/, "");
const newClean = (text) => text.replace(/^(?:\s*[•*-]+[ \t]*(?:\n|$))+/, "");
```

The old expression can remove an opening `**` from bold text and a leading marker from a real list item. The new expression targets marker-only lines instead:

| Input | `oldClean` result | `newClean` result |
| --- | --- | --- |
| `**bold** text` | `bold** text` | `**bold** text` |
| `- first item` | `first item` | `- first item` |
| `"* \n- \n**bold**"` | `bold**` | `**bold**` |

These fixtures were executed with Node.js v22.22.3 and passed. They demonstrate regex behavior only; they are not evidence that the regex fixes every model output.

For production rendering, use a real Markdown parser and sanitize HTML. Add regression tests based on actual captured model outputs, including reasoning-token truncation and marker-only lines.

## References

- [Two bugs that made my AI answers look broken — DEV.to](https://dev.to/tejas_verma_560fe16f42948/two-bugs-that-made-my-ai-answers-look-broken-1ed5)
- Related existing note: [OpenRouter live frontier benchmark: reasoning-token traps](../../../explanations/aimachinelearning/llmevaluation/explanation-openrouter-live-frontier-benchmark-nov-2026.md)
