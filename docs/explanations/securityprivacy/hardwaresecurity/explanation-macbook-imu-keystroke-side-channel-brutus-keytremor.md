---
title: 'MacBook IMU Keystroke Side Channel: BRUTUS Attack and the keytremor Open Implementation'
diataxis: Explanation
domain: security-privacy
topic: hardware-security
source: HackerNews
source_url: https://github.com/ds-kimi/keytremor
date: 2026-12-15
keywords:
- knowledge-base
- hardware-security
- security-privacy
- explanations
---
# MacBook IMU Keystroke Side Channel: BRUTUS Attack and the keytremor Open Implementation

Every keystroke shakes a laptop's chassis by a few hundredths of a g. Apple Silicon MacBooks embed a 6-axis IMU (accelerometer + gyroscope) in the unibody that records this at **800 Hz** — and on macOS 26 an ordinary process can read it with **no permission prompt, no root, and nothing shown in Privacy settings**. Because each key sits at a different spot on the chassis, each key twists the laptop differently, and a small neural network can learn to read the typing back.

![IMU keystroke side-channel attack chain](imu-keystroke-side-channel.svg)

## The attack chain

1. **Keystroke timing** from content-free interfaces: `HIDIdleTime` (an IOKit registry property on `IOHIDSystem`) resets on every HID event and is readable by *any* local process via `IORegistryEntryCreateCFProperty` — polled at >100 kHz it yields sub-millisecond key-down timestamps. `CGEventSourceSecondsSinceLastEventType` discriminates keyboard from trackpad events (only needs a GUI login session).
2. **Vibration capture** from `AppleSPUHIDDevice`, which delivers the raw six-axis IMU stream at ~800 Hz. Its only gates are administrator-group membership at `IOHIDDeviceOpen` plus a per-delivery UID check against the current console owner — conditions the typical sole Mac user's processes inherit automatically. **Toggling Input Monitoring (TCC) has no effect on this path.**
3. **Classification**: a residual CNN (keytremor) / InceptionTime (BRUTUS) maps each ~130–300 ms vibration window to a key; a language model decodes the guesses into words.

The gyroscope carries most of the signal: in keytremor's audited results, gyro-only reaches 66.6% first-guess accuracy while shaking the gyro data out of alignment with keystrokes collapses the gain to chance (~35%), ruling out timing/session artifacts.

## Measured recovery rates

| Setup | Metric | Result |
| --- | --- | --- |
| keytremor, keyboard supplies timing, accel+gyro | characters after LM (unseen sessions) | **87.9%** |
| keytremor, sensor-only end-to-end | characters | 39.1% (onset detection is the open problem: F1 0.76) |
| keytremor, accel only | first-guess key / top-3 | 38.4% / 63.9% |
| keytremor, accel+gyro | first-guess key / top-3 | 67.9% / 88.3% (blind guessing: 3.2%) |
| BRUTUS (arXiv:2609.21569), unseen victim+device | character error rate | 2.5%–10.9% overall; 89.1–97.5% key recovery; some sentences 100% exact with LM |

BRUTUS also profiles **desk surface** and **typing user** without labels — the same signal identifies *where* the laptop sits (per-surface accuracy varies: desk ~70%, towel ~53% in keytremor) and *who* is typing. Threat model: ordinary code running as you — an app, script, or compromised package dependency. Training needs minutes (3 min unlocks; ~15 min of the victim's typing) of labelled typing from the same person on the same machine.

## Defenses (BRUTUS paper + keytremor tooling)

- **Access control**: extend TCC to the `AppleSPUHIDDevice` IOKit path (as already done for Intel power interfaces), and gate `HIDIdleTime` / `CGEventSourceSecondsSinceLastEventType` to remove the content-free timing oracle.
- **Rate limiting**: the standard motion-side-channel defense (iOS caps CMMotionManager ~100 Hz; Android 12 requires `HIGH_SAMPLING_RATE_SENSORS` above 200 Hz). BRUTUS measured the effect on itself: password Top-5 recovery collapses from 96% at 800 Hz to 31% / 8% / **0%** at 200 / 100 / 50 Hz.
- **Noise injection**: driver-level calibrated chassis vibration targeting the keystroke band (keytremor's experimental `shield` buzzes the trackpad haptic motor while you type — implemented and safety-governed but **not yet measured** against an attacker who retrains with jamming on).
- **Detection**: `keytremor whoreads` lists every process holding the motion sensor open, no root needed. Fast User Switching kills the stream within ~3 s; secondary SSH/su users get `kIOReturnNotPrivileged` because their UID differs from the console owner.

## Why this matters

Sensor side channels were previously dismissed on laptops because reading the IMU was *assumed* to require root. The audit showed the privilege boundary is much lower than assumed, and unlike microphone/camera access this channel has no user-visible indicator. Treat IMU access like Input Monitoring: expect OS mediation, prefer hardware with rate-limited sensor exposure, and audit processes holding `AppleSPUHIDDevice` open.

## References

- Open implementation & evaluation: [ds-kimi/keytremor](https://github.com/ds-kimi/keytremor)
- Original attack paper: [BRUTUS — "Et Tu, MacBook?" (arXiv:2609.21569)](https://arxiv.org/abs/2609.21569)
- HN discussion: [MacBooks can feel what you type](https://news.ycombinator.com/) (frontpage 2026-12-14)
