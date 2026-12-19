---
title: 'Zoom Zero-Day RCE in the Custom zlt H.264 Decoder: SPS/SEI Buffer Overflow
  Anatomy'
diataxis: Explanation
domain: security-privacy
topic: web-security
source: HackerNews
source_url: https://mrbruh.com/zoom/
date: 2026-12-08
keywords:
- knowledge-base
- web-security
- security-privacy
- explanations
---
# Zoom Zero-Day RCE in the Custom zlt H.264 Decoder: SPS/SEI Buffer Overflow Anatomy

A published (December 2026) vulnerability-research writeup of an **unpatched zero-day remote code execution path in Zoom's custom video codec** (`zlt` — a hand-written C++ H.264 encoder/decoder). The researcher spent ~60–70 hours over four days finding it manually, partly as a human-vs-AI comparison against A Security's earlier AI-found Zoom RCE. At publication the bug is still present in the latest Zoom builds for Android, Linux, macOS and Windows.

## Reaching the vulnerable code: triage strategy on a 300 MB binary

- The Linux `zoom` binary is a **single 300+ MB monolith** — IDA Pro alone took >3 hours to load it and enumerated **511,697 functions**.
- Working smarter: the Windows/macOS/Android builds are **modular**. Zoom's first-party binaries and libraries export **~70,000 function names across 148 files**, which is enough to map files to functionality.
- `zlt.dll` was identified as a video codec by: (1) exports referencing `Decoder`/`Encoder`, (2) strings for `Width`, `Height`, `Framerate`, and the raw-video `.yuv` format.

The relevant virtual function table decodes to roughly:

```cpp
class zltCDecodeSession {
public:
    virtual ~zltCDecodeSession();
    virtual int Init();
    virtual int Uninit();
    virtual int Decode(zltFrameIn*, zltFrameOut*); // sub_1800307E0
    virtual int Dispatch(uint32_t cmd, void* in, void* out);
    virtual int GetParam(int id, void* out);
    virtual int SetParam(int id, int* arg);
};
```

## Root cause: frame-size derived from attacker-controlled SPS metadata

Inside the `Decode` → `zltDec_DecodeInternal` → software-decoding → `FrameInit` chain:

- **SPS frames** (sequence parameter set: carries width/height metadata) get a **hardcoded 5120-byte buffer**.
- **All other frames** (including SEI supplemental-enhancement metadata frames) get a buffer of `2 * Width * Height`, where width/height are taken from the **previous SPS frame**, bitpacked into `picDims`.
- The computed size flows into `sub_180097D90` → `malloc` with **no cap and no validation against the actual incoming frame size**.

Two independent overflow triggers follow:

1. Send an **SPS frame larger than 5120 bytes**.
2. Send a **valid SPS declaring 1×1 dimensions** (so ~a couple of bytes are allocated), then follow it with an **SEI frame much larger than the buffer** — an uncapped copy.

## Exploitation path

After the frame is copied into the undersized buffer, a subsequent function parses it **through a vtable**. The overflow overwrites that vtable pointer with the address of **shellcode embedded in the same malicious video frame**; when the parser is invoked, execution jumps into attacker code (demonstrated by a marker file created by an arbitrary Linux command). A local PoC was produced with LLM assistance (GLM).

## Precondition: Scalable Video Coding (SVC)

- The vulnerable multi-layer decoder path requires **Scalable Video Coding** to be enabled — Zoom's **servers decide per client** whether the multi-layer path is used (heuristic, undocumented; likely tied to bandwidth and hardware).
- The researcher could not get Zoom to enable SVC in a real meeting from his laptop, so **remote live trigger was never demonstrated**; on **macOS the vulnerable parser is used even without SVC**.
- Platform offsets published for the two key routines (`zltCBsHeaderConvert` header rewriter / uncapped copy):
  - macOS `zlt` 7.2.5.90525: `0xE48D8`, `0xDBF80`
  - Windows `zlt.dll` 7.2.5.51704: `0x180098CB0`, `0x180097F00`
  - Android `libzlt.so` 7.2.5.45052: `0x8ADEC4`, `0x8B6BE0`

## Vendor response

Reported 2026-08-18. Two months later Zoom closed it **Informative**: "Client does not have an overflow issue. The POC invokes the encoding interface directly via a hook, thereby bypassing the pre-encoding stream check." The researcher's rebuttal: **pre-encoding sanitisation on the sender side is irrelevant** — a real attacker controls the sender and simply bypasses it; nothing sanitises frames on the **receiver**. No fix at publication.

## Status and limitations (as of 2026-12-08)

- **No CVE assigned** and no entry in Zoom's public security-bulletin index. Do not confuse it with ZSB-26020, which covers a *different* buffer overflow (a Zoom Phone feature, Windows-only, affecting builds before 7.2.0, already patched).
- As of 2026-12-07, Zoom's own download page still offered **7.2.5 (90525) for macOS — the same build listed as vulnerable** in the research. Routine update compliance does not close this report.
- Coverage gap: **iOS/iPadOS and the browser client are not listed** among affected platforms.
- Caveats on the claim itself: single byline, **no third-party lab replication**; code execution was demonstrated only by feeding the decoder locally; it remains unclarified whether Zoom's servers **discard a malformed video before relaying** it to other participants — much of the real-world remote risk hinges on this.

### Disclosure timeline (DD/MM/YYYY)

| Date | Event |
| --- | --- |
| 14/08/2026 | Research started |
| 17/08/2026 | Buffer overflow found |
| 18/08/2026 | Reported to Zoom |
| 05/10/2026 | Zoom responds, closes as Informative; same-day follow-up |
| 19/10/2026 | Follow-up + intent to publish |
| 20/10/2026 | Zoom demands pre-publication approval (within 48 h of the publish-intent message, after a month of silence) |
| 12/2026 | Writeup published |

## Why this matters

- **Custom codecs in C/C++ are a recurring goldmine** — the same class of bug that motivated Mozilla's $20k bounty for a memory-safe (Rust) FFmpeg AV1 encoder.
- **Client-side sanitisation is not a security boundary** — trust must be on the parsing/receiving side.
- "Not exploitable today" ≠ safe: an unfixed memory-corruption bug is a ticking time bomb as surrounding code changes.
- Good process signal for your own vuln-handling: 2-month silence, closure without technical engagement, and demanding pre-publication approval are exactly what erodes researcher trust.

## Diagram

![Zoom zlt decoder overflow chain](zoom-zlt-buffer-overflow-chain.svg)

## References

- [Finding a zero-day RCE in Zoom's custom video codec (MrBruh's Epic Blog, Dec 2026)](https://mrbruh.com/zoom/)
- [A Security: AI-found Zoom zero-day RCE comparison](https://asecure.life/)
- Secondary coverage (2026-12-07): [Zoom video decoder flaw still unpatched](https://pasqualepillitteri.it/en/news/40242/zoom-video-decoder-flaw-unpatched), [Zoom vulnerability report — what it establishes](https://developerscodex.com/zoom-vulnerability-codec/)
- Related KB note: [libheif HEIC RCE chain](explanation-libheif-heic-rce-chain-openai-sso-takeover.md) — same pattern: memory corruption in a media-parser library reaches RCE through a trusted code path.
