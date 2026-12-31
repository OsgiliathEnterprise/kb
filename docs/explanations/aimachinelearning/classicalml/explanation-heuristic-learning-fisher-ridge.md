---
title: Heuristic Learning with Fisher Vectors and Ridge Regression
diataxis: Explanation
domain: ai-machine-learning
topic: classical-ml
source: HackerNews
source_url: https://trinkle23897.github.io/beating-neural-nets/
date: '2026-12-31'
keywords:
- knowledge-base
- classical-ml
- ai-machine-learning
- explanations
---
# Heuristic Learning with Fisher Vectors and Ridge Regression

The article reports experiments in which coding agents wrote policies using **heuristic learning**: feedback changes policy code directly instead of updating neural-network weights with gradient descent. The ImageNet classifier used Fisher vectors for features and ridge regression for classification, with no neural network or gradient descent in training or inference.

These are the author's reported results from AI-generated code, not an independent reproduction. Treat the metrics as evidence to investigate rather than as a guarantee of general superiority.

![Heuristic learning feature and classifier pipeline](heuristic-learning-fisher-ridge.svg)

## ImageNet pipeline

The reported policy resizes each image to nine scales, derives color and edge-direction features, and compares image patches with 992 common patterns learned from the training set. This produces 239,072 numbers per image, described as one Fisher vector. Ridge regression then solves for class weights directly:

```python
# X holds features, Y labels
# D sets the penalty
W = solve(X.T @ X + D, X.T @ Y)
scores = x @ W  # new photo x
```

A second heuristic rechecks the top 25 predictions. It compares each candidate with 512 related classes and uses their score patterns to adjust uncertain predictions before selecting the top five. The article does not provide the complete implementation in the excerpt, so the pseudocode above is a simplified illustration.

## Reported results

On ImageNet-1K, the article reports:

- AlexNet: 56.5% top-1, 79.1% top-5, 233.09 MiB weights, 17.38 ms single-image p95 on H200.
- Heuristic learning 6.2 Astra: 59.3% top-1, 79.5% top-5, 62.28 MiB weights, 21.54 ms p95.
- Heuristic learning 6.3 Astra: 66.0% top-1, 83.9% top-5, 62.18 MiB weights, 20.77 ms p95.
- ResNet-18: 69.8% top-1, 89.1% top-5, 44.66 MiB weights, 20.98 ms p95.

The heuristic approach beat AlexNet but not ResNet-18 on top-1 accuracy. It also did not win every comparison on other tasks: Fashion-MNIST 93.61% versus 94.77% for a CNN, Omniglot 90.00% versus 93.25%, CamVid 45.1 versus 55.2 mIoU, and NYU Depth V2 mean per-image RMSE 0.83 versus 0.71.

## Wider reported experiments

The same article reports agent-written policies for Atari and MuJoCo. Across 57 Atari games, it reports 19 wins, 1 tie, and 37 losses against Agent57; across 11 MuJoCo tasks, it reports 7 wins, 1 tie, and 3 losses against the strongest neural-net policy. These are author-reported comparisons, not independent reproductions, and the article notes that observation modes, preprocessing, and starting conditions can differ between the compared policies.

## Related KB coverage

- [How LLMs work: forward-pass tutorial](../../../tutorials/aimachinelearning/dlarchitectures/tutorial-how-llms-work-forward-pass.md)

## References

- [Original article: Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/)
- [Related author article: Learning Beyond Gradients](https://trinkle23897.github.io/learning-beyond-gradients/#en)
- [Atari experiment pull request](https://github.com/sail-sg/envpool/pull/462)
- [MuJoCo experiment pull request](https://github.com/sail-sg/envpool/pull/461)
