---
title: Transfer Files Over an Ethernet Patch Cable (Point-to-Point IPv6 + socat)
diataxis: How-to Guide
domain: programming
topic: linux
source: HackerNews
source_url: https://maurycyz.com/misc/etherfiles/
date: 2026-12-29
keywords:
- knowledge-base
- linux
- programming
- how-to
---
# Transfer Files Over an Ethernet Patch Cable (etherfiles)

A dead-simple way to move large files between two machines a few meters apart: connect them with an ordinary Ethernet patch cable and do a bit of IP configuration. No switch, no router, no cloud, no USB cable — just point-to-point wiring. The original source reports **~900 Mbit/s (~6.7 GB/min)** for a nothing-special patch cable; treat that as a source-reported result, not a guarantee, and measure your own NIC/cable/link before relying on it.

## Setup (Linux)

```bash
# On sender...
ip address add dev eth0 fd42:dead:beef::1/48
ip link set dev eth0 up

# On receiver...
ip address add dev eth0 fd42:dead:beef::2/48
ip link set dev eth0 up
```

These commands require sufficient privileges and should only be used on an isolated link you own. Confirm the interface and addresses with `ip -6 addr show dev eth0`; do not run them on a production interface without a rollback plan.

After a few seconds, pings work:

```bash
# On receiver...
ping fd42:dead:beef::1
64 bytes from fd42:dead:beef::1: icmp_seq=1 ttl=64 time=0.649 ms
```

## Transfer with socat

```bash
# Receiver (listen)...
socat - TCP6-LISTEN:1234 | dd status=progress > big_file.tar.gz

# Sender (push)...
socat - 'TCP6-CONNECT:[fd42:dead:beef::2]:1234' < big_file.tar.gz
```

The commands assume Linux, but the underlying trick works everywhere. Start the receiver before the sender; the listener accepts one connection in this example. A ready-made `ethtransfer.sh` script wraps this for file copies. After transfer, compare `sha256sum` output on both sides to detect truncation or corruption.

## Why Ethernet specifically (vs. alternatives)

The comparison below is the original author's experience, not a universal benchmark. Wired LAN, USB4/Thunderbolt, and cloud links can be faster or more convenient depending on the hardware and locations involved.

![Diagram 1 — howto-transfer-files-over-an-ethernet-patch-cable](howto-transfer-files-over-an-ethernet-patch-cable-excalidraw-1.svg)
- **Cloud storage:** glacially slow (slow uplink + provider throttling), transfers data twice, often costs money.
- **WiFi / LAN TCP:** multi-gigabit claims are dubious in practice — walls, interference, dropouts; rarely reached at home.
- **Removable/USB storage:** slow unless you spend a lot, and the *cable* is usually the bottleneck (only one cable+peripheral pair actually hit gigabit, at the right angle). Also copies data on/off the drive, halving effective speed. USB's host/device model makes direct device-to-device awkward — though Linux recently added `/dev/tbstreamX` for USB-C/Thunderbolt/USB4 devices.
- **Ethernet (the original author's recommendation):** in their test it was the most reliable low-cost option. Ethernet is differential (transformers), works point-to-point without a local network, and does not require TCP/IP — raw link-layer frames are also possible on a switched LAN for microcontroller I/O. This is not proof that Ethernet is universally fastest.

## When to use it

Any time you're moving >~10 GB between two machines that are physically close (same room / desk). It's underappreciated for non-internet applications and needs no network infrastructure at all.

## References

- [Transfer files over an Ethernet patch cable (maurycyz.com)](https://maurycyz.com/misc/etherfiles/)
- [ethtransfer.sh helper script](https://maurycyz.com/misc/etherfiles/ethtransfer.sh)

## Operational references (added 2026-12-29)

- [Linux `ip-address(8)` manual](https://man7.org/linux/man-pages/man8/ip-address.8.html) — syntax for adding and inspecting IPv6 addresses on an interface.
- [Linux `socat(1)` manual](https://man7.org/linux/man-pages/man1/socat.1.html) — `TCP6-LISTEN`/`TCP6-CONNECT` address forms and connection behavior.
- [Original etherfiles helper script](https://maurycyz.com/misc/etherfiles/ethtransfer.sh) — review before running; it is third-party code.
