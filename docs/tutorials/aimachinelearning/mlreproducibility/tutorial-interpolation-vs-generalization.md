---
title: 'Tutorial: Why Perfect Interpolation Does Not Guarantee Generalization'
diataxis: Tutorial
domain: ai-machine-learning
topic: ml-reproducibility
source: Developpez / Denis Hulo
source_url: https://denishulo.developpez.com/tutoriels/algo/apprentissage-interpolation-generalisation/
date: 2026-12-28
keywords:
- knowledge-base
- ml-reproducibility
- ai-machine-learning
- tutorials
---
# Tutorial: Why Perfect Interpolation Does Not Guarantee Generalization

A model can reproduce every training observation and still predict new observations badly. This tutorial uses Lagrange interpolation, regression, and a heat-pump electricity-consumption example to separate exact fitting from generalization.

## 1. Interpolate noisy observations

For distinct abscissas, a polynomial of degree at most `n-1` can pass exactly through `n` points. Lagrange's fundamental polynomials are 1 at their own point and 0 at every other point, so the construction enforces the training values exactly.

Try the noisy sine example:

```python
import numpy as np

rng = np.random.default_rng(42)
x = np.linspace(-1, 1, 10)
y = np.sin(np.pi * x)
noise = rng.uniform(-0.3, 0.3, len(x))
y_noisy = y + noise
print(y_noisy)
```

An interpolating polynomial must pass through `y_noisy`, including the noise. Between observations it can follow those perturbations rather than the underlying sine trend. Exact training error is therefore not evidence of good prediction.

## 2. Use regression to approximate a trend

Regression instead minimizes an error criterion such as

```text
J(theta) = sum_i (y_i - f_theta(x_i))^2
theta* = argmin_theta J(theta)
```

It accepts nonzero error on individual observations when that produces a better approximation of the overall relationship. This is especially useful when repeated measurements at similar temperatures vary because of occupancy, water heating, or other unmodeled factors.

## 3. Evaluate on unseen data

Split data into disjoint training and test sets. Fit only on training data, then evaluate on test data that influenced neither parameters nor model selection. For the heat-pump problem, use a past period for training and a later period for testing to match the forecasting use case.

Do not repeatedly tune on the test set; that indirectly turns it into validation data. When observations are scarce, use cross-validation. In **leave-one-out cross-validation**, fit on all observations except `i`, predict observation `i`, and repeat for every observation.

## 4. Reduce overfitting deliberately

Compare model complexity and stability, not just training fit. Reduce complexity, use regularization, obtain representative data, and choose hyperparameters through validation. Predictive performance and stability are related but distinct: a model can generalize well while remaining sensitive to small training-set changes.

The original article includes a complete Python module for reproducing the experiments.

## References

- [Apprentissage interpolation et généralisation — Denis Hulo](https://denishulo.developpez.com/tutoriels/algo/apprentissage-interpolation-generalisation/)
- [Companion Python module](https://denishulo.developpez.com/tutoriels/algo/apprentissage-interpolation-generalisation/fichiers/apprentissage_interpolation_generalisation.zip)
- [An Introduction to Statistical Learning](https://doi.org/10.1007/978-3-031-38747-0)
