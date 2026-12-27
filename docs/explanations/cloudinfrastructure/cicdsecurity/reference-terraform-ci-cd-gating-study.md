---
title: How Safe Is Your Terraform Pipeline? A Study of CI/CD Gating Practices in Public
  GitHub Workflows
diataxis: Explanation
domain: cloud-infrastructure
topic: ci-cd-security
source: 'arXiv: How Safe Is Your Terraform Pipeline? A Study of CI/CD Gating Practices
  in Public GitHub Workflows (arXiv:2612.39463)'
source_url: https://arxiv.org/abs/2612.39463
date: 2026-12-27
keywords:
- knowledge-base
- ci-cd-security
- cloud-infrastructure
- explanations
---
# Terraform CI/CD Gating Practices in Public GitHub Workflows

## Overview

This study examines how Terraform and OpenTofu pipelines in public GitHub Actions workflows handle approval gates, credentials, static analysis, and other risk indicators. The authors coded 127 public workflows across 21 variables and validated a rule-based classifier against hand-coded labels. The results describe the default security posture of infrastructure-as-code pipelines in the public repository ecosystem.

## Study Specification

- **Sample:** 127 public workflows.
- **Variables:** 21, covering approval gates, credential handling, static analysis, and risk indicators.
- **Classifier validation:** 92.4% accuracy, with a 95% confidence interval of [89.8, 94.4], against hand-coded labels.
- **Sampling:** GitHub code search on 18 December 2026 produced about 42,800 candidate workflow results; 300 candidates were sampled and screened to 127 after exclusions for forks, archived or inactive repositories, templates, tutorials, course assignments, demos, duplicate workflows, and destroy-only workflows.
- **Risk classification:** HIGH requires the full combination of auto-approve, a push or multi-event trigger, no environment protection, no manual gate, and static credentials; it is not enough to have only one of these conditions.

## Key Findings

- **96.9%** of included workflows bypass Terraform's interactive approval prompt.
- **40.9%** run with no visible human gate: no environment protection, no approval action, and no dispatch confirmation.
- **OIDC and static credentials each account for 40.9%**, indicating that credential migration is only half-finished.
- Security scanning covers just **7.0%** of repositories.
- Policy-as-code appears in **3.1%** of cases.
- Drift detection appears in **3.1%** of cases.
- **14.2%** of workflows are classified as HIGH risk.

## Relevance to Our Domain

This reference study is relevant to CI/CD security and cloud infrastructure governance. It provides concrete evidence that many IaC pipelines lack visible human approval and security controls. It supports reviewing Terraform/OpenTofu workflows for environment protection, approval actions, credential type, scanning, policy-as-code, and drift detection rather than assuming that a pipeline is safe by default.

## References

- Paper: https://arxiv.org/abs/2612.39463
- Replication package: https://doi.org/10.5281/zenodo.25546273
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39463
