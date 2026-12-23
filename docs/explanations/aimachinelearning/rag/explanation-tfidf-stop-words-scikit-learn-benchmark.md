---
title: 'TF-IDF Stop Words and scikit-learn Defaults: A 59-Article Search Benchmark'
diataxis: Explanation
domain: ai-machine-learning
topic: rag
source: DEV.to Tech News
source_url: https://dev.to/vladimir_beskorovainyi/what-is-tf-idf-i-ran-50-searches-over-59-of-my-own-articles-and-it-lifted-right-answers-from-23-3c3h
date: 2026-12-23
keywords:
- knowledge-base
- rag
- ai-machine-learning
- explanations
---
# TF-IDF Stop Words and scikit-learn Defaults: A 59-Article Search Benchmark

The source article reports a small but concrete lexical-search experiment: **59 English articles**, **50 labelled queries**, and several weighting configurations. Raw word counts put the intended article first **23/50** times. Default scikit-learn TF-IDF reached **35/50**; TF-IDF with English stop words removed reached **39/50**, with the intended article in the top three for all 50 queries and **MRR 0.873**. These are the author's results on one corpus, not a general benchmark.

![TF-IDF search pipeline](tfidf-pipeline.svg)

## Why the default IDF is different from the textbook formula

The textbook inverse-document-frequency term is often written as `log(N / df)`. If a term occurs in every document, that expression is zero. scikit-learn instead defaults to `smooth_idf=True` and computes:

```text
idf(t) = ln((1 + N) / (1 + df(t))) + 1
```

Consequently, a term present in all **N** documents still has IDF **1**, rather than disappearing. The official scikit-learn 1.10.0 `TfidfVectorizer` documentation confirms the smoothed IDF behavior and the other relevant defaults: `norm='l2'`, `use_idf=True`, `sublinear_tf=False`, and `stop_words=None`.

The source's worked values match that formula. For **N = 59** and `df = 16`, `ln(60 / 17) + 1 ≈ 2.26`; for `df = 2`, `ln(60 / 3) + 1 = 4.0`.

## Configuration choices that changed the result

| Setting | Effect in the source experiment | Interpretation |
| --- | --- | --- |
| `stop_words='english'` | Raised first-place results from 35/50 to 39/50 | Removing common words can matter as much as IDF weighting. |
| `sublinear_tf=True` | Changed MRR from 0.828 to 0.839, without changing first places | Replaces term frequency with `1 + log(tf)`, limiting repeated-word dominance. |
| `norm='l2'` | Default | Makes cosine similarity equivalent to a dot product between normalized vectors. |
| Binary term presence | Worst result: 3/50 first and MRR 0.286 | Length normalization can punish long, vocabulary-rich documents. |
| Raw counts + English stop words | 35/50 first and MRR 0.816 | Shows that stop-word removal alone produced part of the early gain. |
| BM25 with `k1=1.5`, `b=0.75` | 37/50 first and MRR 0.852 | The source ran BM25 without a stop-word list, so its comparison with the best TF-IDF was not controlled. |

The source also reports that **26 of the 50 queries began with “what is”**. Its results therefore do not support attributing the improvement to IDF weighting alone: raw counts with stop words removed already reached 35/50, while TF-IDF with stop words removed reached 39/50.

## Implications for RAG and search evaluation

1. **Treat lexical preprocessing as part of the retrieval design.** A fair baseline should state tokenization, stop-word handling, IDF smoothing, term-frequency scaling, and normalization explicitly.
2. **Evaluate by query type.** The article found that short, literal queries containing words such as “what is” were especially vulnerable to common-term domination; paraphrased questions remain a strength of embeddings rather than TF-IDF.
3. **Do not generalize the leaderboard.** The corpus had only 59 documents, and the queries were derived from the articles' own search metadata. Use labelled queries from the target deployment and report recall@k and MRR alongside first-place accuracy.
4. **Consider hybrid retrieval.** Exact identifiers, error codes, and product names favor lexical matching; paraphrases favor embeddings. The existing note [How to Build Hybrid RAG Retrieval: BM25 + Vector Search Merged with Reciprocal Rank Fusion](../../../how-to/aimachinelearning/rag/howto-hybrid-search-bm25-rrf.md) covers rank-based fusion without adding incompatible score scales.

## References

- [Original DEV.to article: What Is TF-IDF? I Ran 50 Searches Over 59 of My Own Articles](https://dev.to/vladimir_beskorovainyi/what-is-tf-idf-i-ran-50-searches-over-59-of-my-own-articles-and-it-lifted-right-answers-from-23-3c3h)
- [scikit-learn user guide: TF-IDF term weighting](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting)
- [scikit-learn API: `TfidfVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [Sparck Jones (1972): A statistical interpretation of term specificity and its application in retrieval](https://doi.org/10.1108/eb026526)
