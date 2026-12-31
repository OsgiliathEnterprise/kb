---
title: Ladybird Windows Alpha Uses a Native x64 Direct3D Build
diataxis: Explanation
domain: developer-tools-practices
topic: browser-internals
source: HackerNews
source_url: https://ladybird.org/posts/windows-alpha/
date: '2026-12-30'
keywords:
- knowledge-base
- browser-internals
- developer-tools-practices
- explanations
---
# Ladybird Windows Alpha Uses a Native x64 Direct3D Build

Ladybird announced a native Windows alpha starting with version **2026.53.0**, released on **30 December 2026**. The announcement includes enough implementation detail to explain the architecture, but it remains an early alpha with limited platform support.

![Ladybird Windows alpha architecture](ladybird-windows-alpha.svg)

## Technical details

- The build is native Windows and currently limited to **x64 PCs**. The download page requires **Windows 10 version 1809 or later**.
- It uses the same browser engine as the macOS and Linux versions, with **Direct3D** page drawing and **GPU video decoding**.
- Web content runs in a sandbox.
- The version integrates Windows services such as spell checking and media controls and can download and install updates.
- Crash reports can be read locally before deciding whether to send them.

Ladybird explicitly does not promise security for the alpha. Its age on Windows also means expected bugs differ from those on macOS and Linux. The announcement is therefore useful as an architecture summary, not as evidence of production readiness.

## Installation verification

The Windows installer is distributed as an **89.3 MB** executable. Ladybird's download page provides a SHA-256 hash, an Authenticode signer check, and a Sigstore build-attestation bundle. The documented checks are:

```powershell
Get-FileHash 'ladybird-2026.53.0-Windows-x64.exe' | Format-List Hash
Get-AuthenticodeSignature 'ladybird-2026.53.0-Windows-x64.exe' | Format-List Status, SignerCertificate
```

The expected publisher is **Ladybird Browser Initiative**. The download page also links a Sigstore bundle and cosign verification instructions for build provenance.

## Security reporting

Ladybird's security policy asks researchers to use GitHub's **private vulnerability reporting** rather than public issues or channels. A useful report includes the tested version or commit, platform, and a minimal reproduction. The project currently offers no bug bounty and says process isolation is still being hardened.

## References

- [Ladybird: Windows alpha announcement](https://ladybird.org/posts/windows-alpha/)
- [Ladybird downloads and release 2026.53.0](https://ladybird.org/download/)
- [Ladybird release notes](https://github.com/LadybirdBrowser/ladybird/releases/tag/2026.53.0)
- [Ladybird security reporting policy](https://github.com/LadybirdBrowser/ladybird/blob/master/SECURITY.md)
