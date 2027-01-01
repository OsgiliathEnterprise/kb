---
title: TryHackMe DICOM and Orthanc command-injection walkthrough
diataxis: Tutorial
domain: security-privacy
topic: web-security
source: DEV.to Tech News
source_url: https://dev.to/sjrf1/tryhackme-aoc-2026-side-quest-3-doctors-orders-3fo5
date: 2027-01-01
keywords:
- knowledge-base
- web-security
- security-privacy
- tutorials
---
# TryHackMe DICOM and Orthanc command-injection walkthrough

This note captures the learning points from a TryHackMe Advent of Cyber CTF walkthrough. Use it only in the authorized lab. The source demonstrates offensive payloads; this note keeps the procedure at a defensive, high level.

## Learning path

1. **Configure and test the lab target.** The walkthrough adds lab hostnames to `/etc/hosts` and checks reachability with `ping`.
2. **Enumerate services.** It uses a full TCP scan with service and script detection:

   ```shell
   sudo nmap -sC -sV -T4 -p- doc.thm
   ```

   The reported lab exposes SSH, HTTP, and a DICOM service on port 11112.
3. **Profile the application and credentials.** The article uses the lab website, OSINT-style username profiling, and a password-spray step against the authorized target.
4. **Inspect DICOM association settings.** It identifies Calling and Called AE Titles and explains `Called AET checking` as a basic access-control mechanism. The lab messages reveal the AE Title and transfer syntax needed for the next step.
5. **Craft a malicious DICOM object with `pydicom`.** The walkthrough places a payload in the `InstitutionName` field, tag `(0008,0080)`, and constructs the required file metadata, identifiers, and one-pixel image data. It also checks the field's 64-character LO limit.
6. **Exercise the vulnerable reception hook.** The source explains that Orthanc's `exec-on-reception` script builds a shell command from `InstitutionName` without sanitization. A crafted field can therefore alter the shell command and start another process.
7. **Analyze post-exploitation.** The walkthrough demonstrates command execution through the archive script and explains how wildcard expansion can be abused when filenames begin with option-like strings.

![DICOM field to shell command data flow](dicom-orthanc-injection-flow.svg)

## Defensive controls

- Treat every DICOM attribute as untrusted data. Do not concatenate it into a shell command; pass arguments as an array without a shell, or use a safely quoted, validated interface.
- Disable or tightly restrict reception hooks that execute commands, and run any required helper as an unprivileged user.
- Keep Orthanc and its dependencies updated, and do not expose DICOM services to untrusted networks without authentication and network controls.
- In archive scripts, avoid wildcard option injection: use explicit file lists or safe globbing, include `--` where supported, and do not run archive jobs as root.
- Add tests that submit malformed `InstitutionName` values and assert that no additional process is started.

## References

- [TryHackMe AoC 2026 — Side Quest 3: Doctors Orders](https://dev.to/sjrf1/tryhackme-aoc-2026-side-quest-3-doctors-orders-3fo5) — original RSS article
