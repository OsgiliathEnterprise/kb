---
title: 'Android 17 QPR2 December 2026 Bulletin: Zero-Click Video Decoder and IMS RCEs'
diataxis: Explanation
domain: security-privacy
topic: mobile-security
source: DEV.to Tech News
source_url: https://dev.to/indirectb/your-phones-video-decoder-has-a-98-and-it-needs-no-tap-from-you-1cl9
date: 2026-12-06
keywords:
- knowledge-base
- mobile-security
- security-privacy
- explanations
---
# Android 17 QPR2 December 2026 Bulletin: Zero-Click Video Decoder and IMS RCEs

The **1 December 2026 Android security bulletin** closes **85 CVEs** in Android 17 QPR2 — the
largest month of the quarter — and three of the fixed bugs are **remote code execution with zero
user interaction** in the System component. Unlike the SMS-of-Death class of bugs (crash-only DoS,
see [SMS of Death note](explanation-android-wap-push-zero-click-telephony-dos.md)), these are
memory-corruption bugs in privileged native parsers that turn an inbound file or network packet
into code execution before the user ever touches the phone.

![Zero-click attack surfaces in the Android 17 QPR2 December bulletin](android-qpr2-zero-click-surfaces.svg)

## The zero-click RCE trio

| CVE | Surface | Component | CVSS | Root cause |
|---|---|---|---|---|
| CVE-2026-59024 | Crafted **MPEG-2 video file** (download, messaging attachment, streaming) | System / media framework, `impeg2d_dec_i_mb_params()` in the MPEG-2 decoder library | **9.8 (Critical)** | Logic error → **out-of-bounds write** during macroblock parameter decoding |
| CVE-2026-59039 | Malformed **IMS / VoLTE signalling** (VoIP calls, presence, RCS on IMS bearers) | System / IMS, multiple source files | **8.1 (High)**, attack complexity High | **Race condition** in IMS service handling |
| CVE-2026-49928 | Attacker on **adjacent network** | System / connectivity | **8.8 (High)** | **Integer overflow → out-of-bounds write** |

Why the media-parser class is dangerous: the vulnerable code sits in a **privileged native process
that parses attacker-controlled data before any user interaction**. A malicious video file
delivered over the internet reaches the decoder as soon as a thumbnail or playback is negotiated —
the article's framing is exactly right: "your phone does not need you to open the file; it only
needs the file to arrive." The 9.8 score reflects network attack vector, no privileges required,
no user interaction.

## Severity ladder across the 85 fixes

- **Critical (local):** CVE-2026-45530 — permission bypass in the **APEX manifest parser**
  (package installer); a malicious app escalates to elevated privileges.
- **Remote privilege escalation, 9.8:** CVE-2026-58982 / CVE-2026-58983 — improper **EAP session
  configuration** handling (Framework and System respectively) allow an unprivileged process to
  access protected data remotely.
- **Remote permission bypass, 9.8, no user interaction:** CVE-2026-58897 — logic error, System
  component.
- The remaining **High** issues span Framework, System, and the **MediaTek and Unisoc chipset
  blobs** (the usual vendor-lag tail — OEM delivery of chipset fixes is the real-world bottleneck).

## The patch-gap trap (the actionable part)

Android 17 QPR2 rolled out in **November on the November patch level**, but Google's December
bulletin is dated **1 December 2026**. Devices shipped or updated before the rollout may run a
"brand-new" Android 17 QPR2 build that still lacks these fixes.

- The **only security-relevant field is the security patch level (SPL)**, not the version number:

  ```bash
  adb shell getprop ro.build.version.security_patch
  # must print 2026-12-01 or later to cover this bulletin
  ```

- Fleet triage (MDM): filter on the SPL property, not on the Android version string.
- Coverage: **23 Pixel models** (Pixel 6a through Pixel 11 Pro Fold) receive this bulletin
  directly; every other device depends on OEM porting speed.
- Ecosystem drag: **~40% of active Android devices still run Android 12 or older**, and
  **Android 13 hit end-of-life in early March 2026** — those devices never receive any of these
  85 fixes. For those fleets, mitigation is removal/quarantine, not patching.

## Hardening beyond the patch

December's **Android Advanced Protection** additions are cheap wins for at-risk users:
**USB protection** (blocks data from untrusted USB devices — the BadUSB attack class) and **no
auto-rejoin of open Wi-Fi networks**. Enable both via Settings → Security & privacy →
Advanced Protection (on supported devices) or the corresponding `settings put secure` keys via MDM
policy.

## Decision rules

1. Patch check = **SPL property**, automated in MDM; treat "up to date" banners as unverified.
2. For unpatchable fleets (Android ≤13): disable auto-fetch of media previews in messaging apps
   where possible, and consider network-level blocking of unknown IMS traffic on corporate devices.
3. Expect OEM lag on the MediaTek/Unisoc blob CVEs — track the SoC vendor advisory, not just
   Google's bulletin.

## Related notes

- [SMS of Death: Zero-Click WAP Push DoS](explanation-android-wap-push-zero-click-telephony-dos.md) — same attack surface class, DoS rather than RCE
- [Mobile-Agent Perception Attack Surfaces](../aiagentsecurity/explanation-mobile-agent-perception-attack-surfaces.md)

## References

- [Your Phone's Video Decoder Has a 9.8 — and It Needs No Tap From You (DEV.to)](https://dev.to/indirectb/your-phones-video-decoder-has-a-98-and-it-needs-no-tap-from-you-1cl9)
- [Silent Strike: Google's December 2026 Android RCE Flaws (Aviatrix Threat Research, 2 Dec 2026)](https://aviatrix.ai/threat-research-center/google-fixes-android-video-decoder-ims-rce-cve-2026-59024-cve-2026-59039/) — independent corroboration of the decoder/IMS RCEs and enterprise exposure framing
- [CVE-2026-59024 vulnerability record (OpenCVE)](https://app.opencve.io/cve/CVE-2026-59024) — out-of-bounds write in the Impeg2d decoder, third-party CVE tracking
- [Android 17 QPR2 Fixes 85 Security Bugs With MPEG-2 and IMS RCE Flaws (TechReactor)](https://www.techreactor.net) — corroborates the 85-CVE count and root causes
