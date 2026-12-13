---
title: 'RRC Ping-Pong: Pre-Authentication Denial-of-Service Loops in 4G and 5G'
diataxis: Explanation
domain: security-privacy
topic: network-security
source: 'arXiv: RRC Ping-Pong: Pre-Authentication Denial-of-Service Loops in 4G and
  5G (arXiv:2611.37545)'
source_url: https://arxiv.org/abs/2611.37545
date: 2026-12-01
keywords:
- knowledge-base
- network-security
- security-privacy
- explanations
---
# RRC Ping-Pong: Pre-Authentication Denial-of-Service Loops in 4G and 5G

## Overview

Accepted at NordSec 2026, this paper shows how coordinated fake base stations (FBSs) can turn a time-limited radio signaling nuisance into a **persistent pre-authentication DoS** against modern smartphones. The core idea — the *Connection-Loop Attack* — keeps the victim device cycling through connection setup on attacker-controlled cells so it never reaches the Idle reselection window needed to find a legitimate network. Three concrete variants (built on RRCRelease, RRCReconfiguration, and RRCReject) were validated in 5G Standalone and 4G across 11 modern smartphones from four SoC vendors.

## Problem Statement

Prior work established that a *single* fake base station can deny service by injecting unauthenticated Radio Resource Control (RRC) messages — but the control plane's pre-authentication phase is exactly where there is no authentication to lean on. The authors' pretests showed modern smartphones don't follow the spec uniformly: vendor-specific hardening (retry budgets, Tracking-Area-scoped failure counters, signal-strength-driven reselection) neutralizes most single-FBS techniques after only a handful of attempts. So the open question was whether those defenses can be circumvented at all.

## Key Contribution

- **Connection-Loop Attack**: coordinated FBSs keep the UE cycling through pre-authentication setup on attacker-controlled cells, denying it the Idle reselection window. Where the network bars a UE by counting attach failures, the redirection *also resets the attach-attempt counter* — defeating the very mechanism that stops single-FBS attacks.
- **Three validated variants** exploiting RRCRelease, RRCReconfiguration, and RRCReject in 5G SA plus the corresponding 4G messages; the Reject variant works with a single cell.
- **Empirical validation on 11 modern smartphones** spanning Qualcomm, MediaTek, Apple, and Google Tensor SoCs — revealing pronounced chipset-dependent deviations in how devices handle the loops.
- Discussion of architectural countermeasures for securing early signaling.

## Technical Approach

The attack exploits spec ambiguities in how UEs count and reset attach attempts across tracking areas and frequency reselections. By alternating redirections between coordinated FBSs (or exploiting a single cell's Reject path), the attacker ensures the UE is always mid-setup when it would otherwise scan for legitimate cells. Because the loop operates entirely in pre-authentication signaling, no valid credentials are needed — making it resource-efficient compared to RF-interference-based DoS, which requires power and proximity.

## Results

- Loop viability confirmed in both 4G and 5G SA on all tested device families.
- Chipset-dependent deviations: the same attack behaves differently across Qualcomm, MediaTek, Apple, and Google Tensor hardware — some vendor hardening holds, others are fully bypassed by the coordinated variant.
- The result is a persistent (not merely time-limited) DoS achievable with modest signaling resources.

## Relevance to Our Domain

- Extends our mobile-security and 5G coverage (cf. TRACE-5G runtime attestation for UEs): while TRACE-5G secures the UE side, this paper shows the *network-facing* pre-auth surface remains exploitable even on modern hardened devices.
- The countermeasure discussion is relevant to carrier/edge-infrastructure teams: early-signaling integrity (authenticating or rate-limiting RRC state transitions) is a gap worth tracking.
- Chipset-dependent behavior underscores that mobile device security testing must be per-vendor, not spec-based.

## References

- Paper: https://arxiv.org/abs/2611.37545
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37545
- Venue: NordSec 2026 (31st Nordic Conference on Secure IT Systems), Aarhus, Denmark
