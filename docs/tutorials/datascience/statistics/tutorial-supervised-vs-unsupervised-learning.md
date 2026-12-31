---
title: 'Supervised vs. Unsupervised Learning: Choose by Whether a Target Exists'
diataxis: Tutorial
domain: data-science
topic: statistics
source: DZone AI/ML
source_url: https://dzone.com/articles/supervised-versus-unsupervised-machine-learning
date: '2026-12-30'
keywords:
- knowledge-base
- statistics
- data-science
- tutorials
---
# Supervised vs. Unsupervised Learning: Choose by Whether a Target Exists

Supervised and unsupervised learning are broad categories, not individual algorithms. The practical distinction is whether the training data contains a known target or ground truth.

## Worked example

Suppose the goal is to predict whether a loan applicant will be approved. A historical dataset can contain applicant attributes, income, credit score, debts, repayment/default history, and the actual `Loan approved` label.

1. Treat each historical row as an observation with features and a target.
2. Train a model using the labeled observations.
3. Test it on observations whose actual outcome is known.
4. Compare predictions with ground truth, record misclassifications, and adjust the model during training.

The target supervises training: if the predicted and actual labels match, no correction is needed; if they differ, the model is adjusted. At deployment, the model can predict a label for a new applicant whose outcome is not yet known.

## Unsupervised learning

If the dataset has no target column but the goal is to discover patterns, use an unsupervised approach. Examples include discovering groups in unlabeled photos, audio, text, or sensor data. The article's next installment covers classification and regression for supervised learning, and clustering and dimensionality reduction for unsupervised learning.

This is an introductory tutorial; it does not provide an algorithm, evaluation metric, or implementation. Use it to choose the learning category before selecting a concrete method.

## References

- [Original article: Supervised vs. Unsupervised Learning and When to Choose Each](https://dzone.com/articles/supervised-versus-unsupervised-machine-learning)
- [RSS feed item used for discovery](https://feeds.dzone.com/link/23558/17578935/supervised-versus-unsupervised-machine-learning)
