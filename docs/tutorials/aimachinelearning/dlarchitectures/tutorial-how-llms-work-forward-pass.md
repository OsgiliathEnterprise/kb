---
title: 'How LLMs Work: Build Intuition for the Forward Pass'
diataxis: Tutorial
domain: ai-machine-learning
topic: dl-architectures
source: HackerNews
source_url: https://www.jonathanlhuang.com/llms/
date: '2026-12-30'
keywords:
- knowledge-base
- dl-architectures
- ai-machine-learning
- tutorials
---
# How LLMs Work: Build Intuition for the Forward Pass

A language model predicts a probability distribution over the next token. The guide starts with a bigram table, then replaces fixed context lookup with learned transformer representations.

![LLM forward pass](llm-forward-pass.svg)

## Walk through the computation

1. **Tokenize the input.** Convert tokens to IDs and look up learned embedding vectors in a matrix such as `WE`.
2. **Create queries, keys, and values.** Learned matrices project each token representation into attention-head spaces.
3. **Add position information.** RoPE rotates query/key dimension pairs so attention can distinguish word order.
4. **Compute scores.** Use `Scores = Q @ K.T`, scale by `sqrt(head_dimension)`, and apply a causal mask so a token cannot attend to future tokens.
5. **Normalize with softmax.** Each row becomes attention weights. Use the numerically stable row-max subtraction shown below.
6. **Aggregate values and project.** Multiply weights by `V`, then apply an output matrix. Add the result through a residual connection.
7. **Apply MLP layers and repeat.** Each transformer block updates the residual stream with attention and an MLP. A final output layer produces logits for next-token probabilities.

```python
def softmax(scores):
    scores = scores - scores.max(axis=-1, keepdims=True)
    numbers = np.exp(scores)
    return numbers / numbers.sum(axis=-1, keepdims=True)
```

The bigram model shows why context matters: the same final token can require different predictions after “France” and “Germany.” A transformer instead updates each token representation using earlier tokens. This is simplified pseudocode, not a complete production transformer; normalization, multiple heads/layers, and other implementation details are omitted.

## Related note

- [Positional embeddings: RoPE, NoPE, and modern LLMs](../../../explanations/aimachinelearning/dlarchitectures/explanation-positional-embeddings-rope-nope-modern-llms.md)

## References

- [Original visual guide: How LLMs work](https://www.jonathanlhuang.com/llms/)
