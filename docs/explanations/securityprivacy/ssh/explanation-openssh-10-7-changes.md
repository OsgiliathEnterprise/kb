---
title: OpenSSH 10.7 changes and the AI vulnerability scanner
diataxis: Explanation
domain: security-privacy
topic: ssh
source: The New Stack
source_url: https://thenewstack.io/openssh-ai-vulnerability-scanner/
date: '2026-12-29'
keywords:
- knowledge-base
- ssh
- security-privacy
- explanations
---
# OpenSSH 10.7 changes and the AI vulnerability scanner

The New Stack reports that OpenSSH 10.7 contained an “unprecedented number of bug fixes” and that Anthropic's OSS Scanner contributed to a sharp increase in security findings and patches. The numerical scanner results are **attributed claims**, not measurements independently reproduced here.

## Reported scanner activity

The article cites Anthropic's December 2026 research update. As of December 15, it says:

- 594 projects had enrolled since the service's October launch.
- OSS Scanner had submitted 85,077 vulnerability reports.
- Anthropic classified 12,253 reports as high or critical.
- Maintainers had patched 21,337 reported issues, including 36% of those Anthropic rated high or critical.
- Median patch time was 6.6 days, falling to 4.7 days for high/critical reports.

Turnaround varied widely by project, from hours to weeks. Maintainers also commonly complained that the scanner rated vulnerabilities more severely than their own threat models warranted. OpenSSH did **not** disclose how many 10.7 changes resulted from Anthropic's scanner, so do not infer a scanner-only share of the release.

## OpenSSH 10.7 changes reported by the article

- `ssh-keygen` changes the default key type generated from Ed25519 to **ECDSA on NIST P-384**.
- The release adds **ES384** support for FIDO and U2F security keys and certificates.
- It adds composite signatures and certificates combining **ML-DSA-87 with ECDSA P-384**.
- The project treats P-384 as an interim option while moving toward post-quantum cryptography.
- Existing Ed25519 keys still work, and users can explicitly generate them. Scripts that invoke `ssh-keygen` without specifying a key type will now produce a different kind of key.

For an explicit local key-generation check, use new filenames rather than risking an existing key:

```bash
ssh -V
ssh-keygen -t ed25519 -f "$HOME/.ssh/id_ed25519_explicit"
ssh-keygen -t ecdsa -b 384 -f "$HOME/.ssh/id_ecdsa_p384_new"
ssh-keygen -l -f "$HOME/.ssh/id_ed25519_explicit.pub"
```

These commands illustrate explicit algorithm selection; they are not a mandatory migration procedure. Back up keys, review the generated public-key fingerprints, and test compatibility before replacing production keys. Check the exact 10.7 release notes and your distribution's package advisories before changing algorithm allowlists or key policy.

## Why the release cadence changed

OpenSSH says some vulnerabilities found by AI tools were later independently discovered by other researchers. Maintainers therefore worried that attackers could find the same bugs while completed fixes waited for the next scheduled release. Version 10.6 introduced more frequent releases so fixes could reach users sooner.

The article also describes a remotely exploitable client use-after-free involving session multiplexing in non-default `-O proxy` mode when connecting to a trusted but hostile server; Anthropic and five other parties reportedly reported it. Apart from the first three vulnerabilities in the 10.7 security section, maintainers described the bugs as limited impact, unlikely in practice, or dependent on unusual configuration combinations. Those are maintainer assessments, not a blanket severity rating for every finding.

## Practical interpretation

AI scanning can increase report volume and accelerate fixes, but report count is not equivalent to verified exploitability. Human triage still needs to establish reachability, configuration prerequisites, and realistic threat impact. Faster release cadence reduces patch delay, while new default key generation is a compatibility consideration rather than a reason to discard existing Ed25519 keys.

## References

- [The New Stack: OpenSSH packed more than a year's worth of changes into 10 weeks](https://thenewstack.io/openssh-ai-vulnerability-scanner/)
- [OpenSSH release notes linked by the article](https://www.openssh.com/releasenotes.html)
- [Anthropic OSS Scanner December 2026 research update linked by the article](https://www.anthropic.com/research/oss-scanner-dec-2026)
