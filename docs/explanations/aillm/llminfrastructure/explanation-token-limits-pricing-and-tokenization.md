---
title: Token Limits, Pricing, and Why Token Counts Vary by Language
diataxis: Explanation
domain: AI-LLM
topic: LLM-Infrastructure
source: DEV.to Tech News
source_url: https://dev.to/sauliussteponkus/tokens-not-words-how-ai-limits-and-pricing-actually-work-2o20
date: '2026-12-31'
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- explanations
---
# Token Limits, Pricing, and Why Token Counts Vary by Language

Tokens are the units used by language models for context limits, latency, and token-based billing. They are not words or characters, and their meaning is tokenizer-specific.

## What the article establishes

- A token can be a whole word, part of a word, a space plus a word, punctuation, or a fragment of a number.
- The commonly quoted English estimate of roughly four characters or three quarters of a word per token is only a rule of thumb. The same text can produce different counts with different model encodings, languages, capitalization, and surrounding spaces.
- A context window is expressed in tokens and includes both input and generated output. Consequently, a long prompt and a long answer compete for the same budget.
- Token-based prices can differ for input, cached input, output, and reasoning tokens. Visible answer length is therefore not a reliable proxy for billed usage.

## Practical implications for applications

1. **Measure instead of estimating in production.** Use the target model's tokenizer for plain text, and inspect the API's actual usage response after a request. For OpenAI Chat Completions, the documented usage fields include `prompt_tokens`, `completion_tokens`, and `total_tokens`; Responses uses `input_tokens`, `output_tokens`, and `total_tokens`.
2. **Count the complete request when formatting matters.** Message roles, tools, schemas, images, and files can add tokens beyond a plain-text count. OpenAI's Responses input-token counting API is intended for complete Responses input formats.
3. **Reduce avoidable context.** Send only relevant sections, remove repeated boilerplate, use structured output where appropriate, and start a new conversation when old context is no longer needed.
4. **Use ordinary code for exact character tasks.** Tokenization explains why tasks such as counting letters or reversing a string can be awkward for a model; it does not make those tasks a substitute for deterministic software.

For the Responses API, the input-token counting endpoint `POST /v1/responses/input_tokens` is free and does not consume the model's normal inference quota. It counts request structure such as message roles and boundaries, but does not predict generated output. Reasoning tokens count toward output usage and are billed as output tokens even when they are not visible in the answer.

## KB cross-reference and gap

The existing public note [Count LLM Tokens Before the Call](../../../how-to/aillm/llminfrastructure/howto-tiktoken-token-budgeting-chunking.md) already provides model-specific `tiktoken` commands and warns against relying on a single character-per-token ratio. This article adds a useful explanation of language-dependent tokenization and the relationship between tokens, context limits, and price categories, but it does not provide a production implementation by itself.

## References

- [Original DEV.to article: Tokens, Not Words](https://dev.to/sauliussteponkus/tokens-not-words-how-ai-limits-and-pricing-actually-work-2o20)
- [OpenAI Help Center: Understanding and counting tokens](https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them)
- [OpenAI tiktoken repository](https://github.com/openai/tiktoken)
- [OpenAI Responses input-token counting API](https://developers.openai.com/api/reference/resources/responses/subresources/input_tokens/methods/count)
- [Related KB note: token budgeting and chunking](../../../how-to/aillm/llminfrastructure/howto-tiktoken-token-budgeting-chunking.md)
