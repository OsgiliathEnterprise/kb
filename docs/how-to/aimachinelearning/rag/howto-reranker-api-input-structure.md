---
title: Structure Query and Document Inputs for Reranker APIs
diataxis: How-to Guide
domain: ai-machine-learning
topic: rag
source: DEV.to Tech News
source_url: https://dev.to/mtbdorion/how-to-structure-query-and-document-inputs-for-reranker-apis-2503
date: '2026-12-29'
keywords:
- knowledge-base
- rag
- ai-machine-learning
- how-to
---
# Structure Query and Document Inputs for Reranker APIs

A reranker accepts one user query and an array of candidate passages, then returns ranked candidates. Keep each passage as a separate string; concatenating candidates into one string prevents the API from ranking and identifying them individually. Request envelopes differ by provider, so copy the selected model's documentation rather than mixing examples.

The article compares Baishan Intelligent Computing and Alibaba Cloud Bailian. The examples below are structural illustrations, not tested requests.

## Baishan top-level envelope

```json
{
  "model": "qwen3-vl-rerank",
  "query": "Which passages explain incident retries?",
  "documents": [
    "First retry after a timeout.",
    "The database index was stale."
  ],
  "top_n": 1
}
```

Baishan expects `model`, `query`, `documents`, and optional `top_n` at the top level. Its results are already ordered by descending relevance score.

## Bailian nested envelope

```json
{
  "model": "qwen3-vl-rerank",
  "input": {
    "query": "Which passages explain incident retries?",
    "documents": [
      "First retry after a timeout.",
      "The database index was stale."
    ]
  },
  "parameters": {
    "top_n": 1
  }
}
```

Bailian places `query` and `documents` inside `input`, and `top_n` inside `parameters`. Missing-field or invalid-request errors often come from using the other provider's envelope.

## Preserve candidate identity

Each result has a zero-based index into the original `documents` array. Keep that array in its original order so the application can recover the passage even when the response omits document text. Where supported, Bailian's `return_documents` option can request text in the response; do not assume it for every model.

`top_n` limits the number of returned ranked results, not the number of candidates submitted. If fewer results return than expected, check `top_n` before changing the retrieval pipeline.

Scores are ranking signals, not probabilities that an answer is correct. Do not compare scores across providers or models unless their documentation defines a common scale. Bailian's multimodal reranker can accept specified image and video objects, but text-only models should not be assumed to support them.

## References

- [DEV.to article](https://dev.to/mtbdorion/how-to-structure-query-and-document-inputs-for-reranker-apis-2503)
- [Upstream Massive Tokens article](https://massivetokens.com/article/en/detail/2026/12/28/0ekgkyanf2.html)
