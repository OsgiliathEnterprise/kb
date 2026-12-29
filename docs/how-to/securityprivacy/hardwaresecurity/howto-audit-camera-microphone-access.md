---
title: How to Know Your Devices’ Cameras and Microphones Aren’t Spying on You
diataxis: How-to Guide
domain: security-privacy
topic: hardware-security
source: Wired
source_url: https://www.wired.com/story/how-to-know-your-devices-cameras-and-microphones-arent-spying-on-you/
date: '2026-12-29'
keywords:
- knowledge-base
- hardware-security
- security-privacy
- how-to
---
# How to Know Your Devices’ Cameras and Microphones Aren’t Spying on You

Use OS indicators and permission settings as a first audit, not as proof that surveillance is impossible. The checklist below follows the Wired article's Windows, macOS, iOS, and Android guidance.

## Audit the indicators and active app

- **Windows 11:** a camera light normally turns on while the camera is in use; if there is no light, Windows reports camera activation. A microphone icon appears in the taskbar while the microphone is in use. Review recent app activity history, including browsers.
- **macOS:** the screen shows a green dot/icon for camera use and an orange dot/icon for microphone use; Control Center identifies the active application. Most Macs also have a green camera light, although the article notes a MacBook Neo exception to that light.
- **iOS and iPadOS:** green indicates camera use and orange indicates microphone use. Open Control Center to see the application using the device.
- **Android:** since Android 12, the top-right icon appears and shrinks into a dot while a camera or microphone is active. Swipe down and tap the icon to identify the application.

Websites and applications may also ask for permission before access. Treat an unexpected prompt or active indicator as a reason to inspect the app rather than dismissing it.

## Revoke access by operating system

1. **Windows 11:** open `Settings → Privacy & security → Camera` or `Microphone`. Microsoft Store apps can be toggled individually. Non-Store desktop apps are controlled by one `Desktop apps` toggle, so blocking them can require disabling all of them, including the browser; the article describes an experimental build with per-app desktop controls.
2. **macOS:** open `System Settings → Privacy & Security → Camera` or `Microphone`, then disable access for apps you do not trust.
3. **iOS/iPadOS:** open `Settings → Privacy & Security → Camera` or `Microphone`, then revoke unnecessary app access.
4. **Android:** open `Settings → Privacy & security → Privacy Dashboard → Camera` or `Microphone`. Review each app and, where offered, choose access **only while using the app** rather than always allowed.

## Caveats and physical protection

The article says there is no documented case of major tech companies bypassing these OS features to sell ads, but that is not a guarantee against compromise. It cites Predator spyware bypassing iPhone indicators and a 2024 demonstration by Andrey Konovalov on classic ThinkPad laptops that recorded video without the indicator light. Those examples require existing malware or an attacker with physical access; indicators can therefore be bypassed in a compromised system.

If you do not regularly use the camera and want a physical safeguard, covering the lens works regardless of the OS indicator. Continue to keep the device updated and revoke unnecessary permissions.

## References

- [Wired: How to Know Your Devices’ Cameras and Microphones Aren’t Spying on You](https://www.wired.com/story/how-to-know-your-devices-cameras-and-microphones-arent-spying-on-you/)
