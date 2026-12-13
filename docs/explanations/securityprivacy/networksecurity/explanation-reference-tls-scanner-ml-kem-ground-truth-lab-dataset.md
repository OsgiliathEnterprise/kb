---
title: A Ground-Truth Lab Dataset for Testing How TLS Scanners Report ML-KEM Key Exchange
diataxis: Explanation
domain: security-privacy
topic: network-security
source: 'arXiv: A Ground-Truth Lab Dataset for Testing How TLS Scanners Report ML-KEM
  Key Exchange (arXiv:2612.05462)'
source_url: https://arxiv.org/abs/2612.05462
date: 2026-12-05
keywords:
- knowledge-base
- network-security
- security-privacy
- explanations
---
# A Ground-Truth Lab Dataset for Testing How TLS Scanners Report ML-KEM Key Exchange

## Overview
Organisations migrating to post-quantum cryptography use TLS scanners to check whether their servers negotiate hybrid or post-quantum key exchange — but the scanners themselves are rarely tested against servers whose behaviour is known. This paper releases a small ground-truth regression dataset: twelve lab endpoints whose negotiated behaviour was independently confirmed, plus scored results for four open-source scanners and the captured traffic as evidence.

## Problem Statement
Scanner output is the primary signal security teams use to track PQ-TLS adoption, yet no public dataset with verified labels existed against which scanner correctness could be checked — false confidence in "ML-KEM supported: yes/no" answers propagates directly into migration decisions.

## Key Contribution
- A regression dataset of 12 lab endpoints (nginx + OpenSSL 3.5) covering hybrid and pure ML-KEM key-exchange states; labels confirmed by two capture parsers and, where possible, two client implementations across six recorded runs (1,764 handshakes).
- Scored evaluation of four scanners in default invocation: sslscan 2.2.3, testssl.sh 3.2.5, SSLyze 6.1.0, pqaudit 0.2.0 — with all 27,387 TCP port-443 connections made during the primary experiment captured as evidence.
- Methodological controls: output mappings frozen after a disclosed scored pilot and before the primary scored output was read; SSLyze 6.3.1 verified to give the same mapped answers as 6.1.0 in a separate comparison.
- Full data, code, and evidence released for byte-for-byte replay.

## Scanner Scorecard (Reference)

| Scanner | Version | Findings |
|---|---|---|
| sslscan | 2.2.3 | No wrong scored answer on capability/version questions; captured traffic exposed a malformed ClientHello — since fixed upstream, fix confirmed on 2.2.4 |
| testssl.sh | 3.2.5 | No wrong scored answer on capability/version questions; malformed ClientHello found in captures — since fixed upstream (pinned dev snapshot verified) |
| SSLyze | 6.1.0 / 6.3.1 | Does not test for ML-KEM groups at all (as its 7.0.0 release notes indicate); a tested dev snapshot correctly answered the nine strict-policy cells where 6.x omitted ML-KEM groups |
| pqaudit | 0.2.0 | Could not complete certificate validation against the lab's private CA; 0.3.0 (with and without its new CA option): 18 correct, 2 wrong, 16 abstained on the four accuracy questions, plus 12 descriptive-only cells |

Cross-cutting: **no scanner gave a false-positive answer** on hybrid or pure ML-KEM support — failures are omissions, not fabrications.

## Relevance to Our Domain
A directly usable regression suite for teams validating their PQ-TLS posture: if you rely on sslscan/testssl.sh/SSLyze/pqaudit in CI or audit tooling, this dataset tells you exactly what each version gets right, wrong, or silently skips — notably SSLyze 6.x's total omission of ML-KEM groups. Pairs with our how-to on post-quantum Wi-Fi key establishment and the WireGuard PQ PSK mitigation note: those cover protocol design; this covers *measurement*.

## References
- Paper: https://arxiv.org/abs/2612.05462
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05462
