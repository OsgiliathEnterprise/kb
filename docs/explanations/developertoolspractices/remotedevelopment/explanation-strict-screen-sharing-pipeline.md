---
title: 'Strict Screen Sharing: ScreenCaptureKit, VideoToolbox, and Tailscale'
diataxis: Explanation
domain: developer-tools-practices
topic: remote-development
source: HackerNews
source_url: https://strict.ai/blog/peer-to-peer-mac-screen-sharing
date: '2026-12-30'
keywords:
- knowledge-base
- remote-development
- developer-tools-practices
- explanations
---
# Strict Screen Sharing: ScreenCaptureKit, VideoToolbox, and Tailscale

Strict describes a peer-to-peer macOS screen-sharing path that uses Apple's capture and video frameworks on both ends, with Tailscale for identity and connectivity rather than a conventional WebRTC stack.

![Strict screen sharing pipeline](strict-screen-sharing-pipeline.svg)

## Pipeline

1. **Capture on the host:** `ScreenCaptureKit` and `SCContentFilter` select the display and exclude the application's own windows from sharing.
2. **Encode on the host:** `VideoToolbox` compression sessions produce real-time HEVC or H.264. The article emphasizes hardware encoding, no B-frame reordering, `MaxFrameDelayCount=1`, and constant quality control to avoid latency spikes.
3. **Transmit:** frames travel over a custom TCP stream on port **52948**. Parameter sets and access units are copied once for repeated use rather than regenerated per frame.
4. **Decode on the client:** hardware `VTDecompressionSession` output is written into an `IOSurface`, avoiding a CPU copy into a bitmap.
5. **Connect and interact:** Tailscale supplies peer identity and connectivity; same-owner devices can auto-approve, while other devices require confirmation. Input events use a compact 24-byte packet format. macOS Keep-Awake can prevent sleep during a session.

This is a product-specific architecture description, not a independently verified performance benchmark. Browser WebRTC implementations remain useful when interoperability, NAT traversal breadth, or existing browser clients matter more than this native macOS path.

## References

- [Original article: Peer-to-Peer Mac Screen Sharing](https://strict.ai/blog/peer-to-peer-mac-screen-sharing)
- [Strict screen-sharing features](https://strict.ai/features/screen-sharing)
