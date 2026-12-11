---
title: 'Breaking HDCP 2.x Part 1: Receiver Keys Extracted from Public Firmware and
  Rebuilt on an FPGA'
diataxis: Explanation
domain: security-privacy
topic: iot-firmware-security
source: Binary Ninja Blog
source_url: https://binary.ninja/2026/12/10/breaking-hdcp-2x-keys-in-the-firmware.html
date: '2026-12-11'
keywords:
- knowledge-base
- iot-firmware-security
- security-privacy
- explanations
---
# Breaking HDCP 2.x: Receiver Keys Found in Plain Sight

> **Source-verification note (2026-12-11, KB Zookeeper):** corrected against the full Binary Ninja post — the key-inventory table, confirmed handshake models, LC128 corpus statistics, HDMI pin roles, the DCP quote, and the disclosure timeline were fixed; an unsupported "revoked identity" entry was removed. Original source URL in frontmatter was also wrong and is now corrected.

## Overview

Xusheng Li (senior security researcher, 15+ years in set-top boxes, game consoles, automotive infotainment) extracted **HDCP 2.x receiver certificates and private keys from public firmware updates** of commercial monitors — 12 receiver identities across **814 distinct firmware images** (303 models, 31 brands). With AI agents he then re-implemented the entire HDCP 2.x receiver stack on an AMD/Xilinx ZCU104 FPGA board ($1,678 new, 8-week lead time; he bought a cheaper used one), producing a working receiver that authenticates to a MacBook Pro and decrypts protected HDMI video — verified on Widevine-protected Blender Open Movie *Sintel* frames; Netflix 4K (3840×2160) capture in Safari confirmed but withheld from the post. Published 2026-12-10. Part 2 will cover mechanisms that recover keys when they are **not** in firmware.

The most disorienting part: the **first AI agent tasked with hunting ACR (automatic content recognition) behaviour in monitor firmware accidentally stumbled into the HDCP receiver key** — the certificate had a valid DCP signature and the private key matched its public key, so it was a working identity, not a stray string. That prompted the pivot.

## HDCP Background (why it is still standing)

- HDCP protects the HDMI link: receiver presents a certificate with a **1024-bit RSA** public key; after authentication and key exchange both sides hold a 128-bit session key `Ks`. HDCP runs on the display link even when the stream itself has other DRM.
- HDCP 1.x: broke in 2010 (master key published), forcing a redesign.
- HDCP 2.1: **analysed by Matthew Green in 2012** → spec bumped to 2.2. HDCP 2.3 is the current revision; its cryptographic design "appears to have withstood the test of time" — the problems found here are procedural, not cryptographic. DCP (Digital Content Protection LLC) administers the programme.
- **The content cipher key is `Ks ⊕ LC128`** — `LC128` is a globally shared 128-bit constant, not per-device.
- **The legal moat**: the public DCP HDCP license agreement imposes **US $1,000,000 liquidated damages** for an adopter's material breach of confidentiality. Only signatories may legally build/ship HDCP receivers — which is why no open-source implementation exists.

## Key Inventory Found in Public Firmware

Scope: **814 distinct firmware images, 303 models, 31 brands → 12 distinct receiver identities + private keys**. Top affected brands: Samsung 71 models, LG 68, ASUS 27, Gigabyte/AORUS 18, KTC 15, HP & I-O DATA 13 each, MSI 11. Some keys sat adjacent to their certificates; others needed work — e.g. a Sony INZONE M9 II update hid the key in an encrypted MStar secure-store record, and the agent found the AES constant needed to decrypt it elsewhere **in the same public image**.

| # | Receiver ID (truncated) | Cert SHA-256 prefix | Representative firmware/device |
|---|---|---|---|
| 1 | `9583…` | `10d8…` | LG 27UP850; Titan Army G27E8S |
| 2 | `39b1…` | `11c2…` | ASUS PA32UCX |
| 3 | `19b2…` | `1e97…` | Gigabyte M27Q; MSI MAG274QRF |
| 4 | `d235…` | `2f75…` | Elo 1302L; **Samsung U32J590 (confirmed live handshake)** |
| 5 | `1636…` | `6dfd…` | CORSAIR XENEON 315QHD165; Gigabyte G24F 2 |
| 6 | `4f5f…` | `7a0a…` | Samsung S60D |
| 7 | `0ec1…` | `b82c…` | Sony INZONE M9 II |
| 8 | `5019…` | `c030…` | LG 34WQ75C family |
| 9 | `b840…` | `c91c…` | I-O DATA LCD-GCU321HXAB |
| 10 | `f65d…` | `f7b5…` | Dough Spectrum One |
| 11 | `3c4e…` | `f8f3…` | **Pixio PX278 Wave (confirmed live handshake)** |
| 12 | `3c9c…` | `bb7e…` | LG G5 TV |

Identities are shared across many model images — plausibly reuse of the same scaler/HDCP receiver chip/third-party component with a credential already provisioned. Only a few models were handshake-tested (testing all is impractical), but all 12 recovered keys are valid and usable for decryption.

## Two Verification/Extraction Routes

### Route A — Live handshake proof + an LC128 oracle

- **Live handshakes**: HDCP handshake uses HDMI pins 15 and 16 as data lines, pin 17 as ground; no video-lane decoding needed. With an HDMI pinout breakout + Saleae logic analyzer (macOS helpfully initiates HDCP even on the plain desktop), a **Pixio PX278 Wave** and a **Samsung U32J590** presented leaked identities. **Pixio's security team confirmed** the exposed identity/private key are the ones its monitor actually uses and is working on a fix. Plot twist: an LG 27GR83Q-B presented a *different* certificate than the one in its firmware (LG confirmed devices use a different certificate) — Li later found a way to break the protection and dump keys from the physical unit (Part 2).
- **LC128 recovery**: HDCP 2.x doesn't use `Ks` directly — the content key is `Ks ⊕ LC128`, and the AI agent initially *failed* to find LC128 in any monitor firmware (it reasoned it was baked into crypto hardware). The fix: look at the **source** end of the cable. The agent inventoried HDCP *source* device firmware and found a **OnePlus 7 Pro (GM1915, Android 11 build from April 2022)** whose TEE application `dxhdcp2` visibly loads LC128. Li bought a used unit on eBay; the TEE app refused to run rooted, so the agent adapted a **CVE-2023-33107 GPU-driver exploit** for root in ~5.5 hours unattended. Still couldn't dump secure memory — instead the agent exploited the TEE app's `VerifyFile` prefix oracle (`DxProvisioning_VerifyBufferAgainsSfsFile` on `/persist/data/dxhdcp2/dxhdcp2/lc128.dat`): each byte position costs at most 256 trials, ≤2,048 total.
- **LC128 as a validation oracle**: with the 16 bytes in hand, a re-search found the exact constant in **627 of the firmware files** (in 262 of those, the complete DCP public key sat immediately after it) — so LC128 is a *global shared secret*, and once known, a candidate private key in any public firmware update can be **confirmed as a real HDCP key by static analysis alone**. In an LG 27GN950 image the agent even found the AEON loop XOR-ing LC128 with the session key byte-by-byte; Li released a Binary Ninja plugin for the AEON R2 architecture on GitHub.

### Route B — Source-side: HDMI RX IP blocked by the licence

The "easy road" was AMD/Xilinx's HDMI RXSS HDCP IP on the ZCU104. Blocked: AMD's docs gate the IP behind HDCP-adopter licensing, and **the licence file is actually checked at use time** — the DCP Adopter Agreement's confidentiality term enforced in software. Li's note: it isn't DRM theatrics, it's the $1M-per-breach agreement. The AI agents then **re-implemented the HDCP receiver stack for the FPGA from scratch** — many iterations over FPGA logic, receiver software, simulation, synthesis, timing, captures — **more than 24 hours of wall time**. The board eventually authenticated with a MacBook Pro using recovered identities; all 12 keys work; encrypted pixels were captured and decrypted with LC128 (Sintel test frames; Netflix 4K confirmed, withheld).

## Cryptographic & Process Observations

- Receiver keys are **RSA-1024**; Li: as of Dec 2026 it is "past time" for something better, "especially with all the chatter about upcoming AI-cryptographic-doom."
- **Revocation has never been used**: DCP's published HDCP 2.x revocation message (SRM) contains **no revoked receiver IDs**. Distribution is also weak — SRMs travel with protected content and embedded sources may never fetch updates. Revocation is the only control that could kill leaked keys, and it is inert.
- **Removal is structurally hard**: replacing a leaked identity in shipped monitors requires delivering a *new private key* — shipping it in another downloadable firmware image would let anyone extract it again.
- One analyzed firmware image had **update checks that were CRC32-only with no signature verification** — an attacker-modified firmware able to read the private key could leak it via display/HDMI interfaces.
- DCP acknowledged the report and forwarded it internally, but said it does not discuss testing, compliance, or legal outcomes with outside parties, so it "will not be able to answer any questions regarding this matter."

## Disclosure Timeline (selected)

| Date | Event |
|---|---|
| 2026-10-10 | Initial report to DCP and to Pixio, LG, ASUS, MSI |
| 2026-10-12 | DCP acknowledged, forwarded to legal/compliance; Lightware and Harman/JBL notified |
| 2026-10-14 | LG asked for evidence; Li provided URLs, hashes, offsets, extraction steps; Pixio pulled firmware downloads |
| 2026-10-22 | LG assessed keys as "unused default data", claimed low risk |
| 2026-10-30 | Pixio verified handshake capture, proposed solution |
| 2026-11-11 | LG stated production keys are separate, agreed to protect default keys; Li reported a 3rd exposed key |
| 2026-11-12 | Security report to Samsung (three exposed keys + live handshake data) |
| 2026-11-16 / 11-25 | Pixio, then LG, confirmed the vulnerability and planned a solution |
| 2026-12-08 | Li reported a new exploit dumping the *active* key on monitor firmware (Part 2 material) |
| 2026-12-09 | DCP notified of the upcoming blog post |

## Practical Recommendations (from the article)

1. **Per-device secrets.** LC128 being global (and its constant present in 627 firmware files) makes one leaked value a universal key; per-device/per-deployment secrets contain blast radius — but secure provisioning at scale is costly, especially for low-cost displays.
2. **Authenticated updates** (one analyzed image had only CRC32).
3. **Non-exportable keys** — bind receiver keys to hardware with a protected use-path so ordinary firmware cannot read them.
4. **Use revocation.** A receiver-key programme is only as good as its SRM path.
Li adds: expect these failures to motivate an HDCP 3.x-style redesign of shared secrets and revocation.

## Why This Matters (analysis)

- **AI-agent amplification of embedded RE**: an agent set on one task (ACR hunting) surfaced the key by accident; agents then did the exhaustive 814-image sweep, the TEE oracle exploitation, the n-day root, and the from-scratch FPGA receiver rebuild. Extraction-to-capability time collapsed to ~24 h of wall time.
- **Legal + technical moats decay together**: the $1M agreement kept implementations closed, but firmware-side key leaks plus a public LC128 oracle mean economic deterrence protects nobody whose keys shipped in plaintext firmware.
- **Revocation is the missing control**: an always-empty SRM converts every leak into a permanent one.

## See Also

- `security-privacy/iot-firmware-security/explanation-eufy-homebase2-firmware-wifi-credentials-uart.md` — same pattern: secrets derived/embedded in firmware, extracted over UART.
- `security-privacy/hardware-security/` — glitching and debug-interface attacks (Mercury/ChipOne).
- `security-privacy/cryptographic-primitives/` — RSA parameter-leak attacks (Crafting RSA).

## References

- [Breaking HDCP 2.x — Part 1: Keys in the Firmware — Binary Ninja Blog](https://binary.ninja/2026/12/10/breaking-hdcp-2x-keys-in-the-firmware.html) (Xusheng Li, 2026-12-10)
- [Matthew Green: Cryptanalysis of HDCP v2 — Cryptography Engineering](https://blog.cryptographyengineering.com/2012-08-27/reposted-cryptanalysis-of-hdcp-v2/)
- [DCP HDCP License Agreement (liquidated damages clause)](https://www.digital-cp.com/sites/default/files/licenses/HDCP%20License%20Agreement_March%2014%202024--FOR%20REVIEW%20ONLY.pdf)
- [DCP published HDCP 2.x SRM (empty revocation list)](https://www.digital-cp.com/sites/default/files/resources/HDCP2.SRM)
- [xusheng6/aeon-r2-architecture — Binary Ninja plugin](https://github.com/xusheng6/aeon-r2-architecture)
- [AMD/Xilinx ZCU104 Evaluation Kit (Zynq UltraScale+ RFSoC)](https://www.amd.com/en/products/adaptive-socs-and-fpgas/evaluation-boards/zcu104.html)
