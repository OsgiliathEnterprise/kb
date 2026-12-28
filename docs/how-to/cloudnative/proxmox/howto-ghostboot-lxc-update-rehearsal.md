---
title: Rehearse Proxmox LXC updates with Ghostboot's sealed fake internet
diataxis: How-to Guide
domain: cloud-native
topic: proxmox
source: DEV.to Tech News
source_url: https://dev.to/mealiclay01/ghostboot-rehearsing-proxmox-lxc-updates-inside-a-fake-internet-3h49
date: '2026-12-27'
keywords:
- knowledge-base
- proxmox
- cloud-native
- how-to
---
# Rehearse Proxmox LXC updates with Ghostboot's sealed fake internet

Ghostboot is an early-prototype Python tool for booting a copy of an unprivileged Proxmox LXC container in a sealed network and reporting outbound changes caused by an update script. It runs as root on the Proxmox host. It is not a malware sandbox: clones share the host kernel, and it should only be used for your own update rehearsals.

![Ghostboot sealed-network rehearsal flow](ghostboot-sealed-network.svg)

## Procedure

1. Use a test container and a snapshot. The repository README says it was tested on Proxmox VE 9.3 with an unprivileged LXC container; virtual machines are not supported.
2. Copy `ghostboot.py` to the host and inspect what the clone does at boot:

   ```bash
   python3 -I ghostboot.py run 105 --seconds 90
   ```

3. Rehearse an update script with two unchanged baseline clones and one changed clone:

   ```bash
   python3 -I ghostboot.py rehearse 105 --change update.sh
   ```

   Reports are written to `/root/ghostboot`. Exit code `0` means no difference was observed, `1` means a difference was found, and `2` means the run failed or was unreliable.
4. Optional package/image gates are deliberately narrow allowlists, not general internet access. The README warns that a mirror or registry can observe requested paths or tags; do not use them with a script you suspect is malicious.

## How the isolation works

- The clone's NIC attaches to a portless bridge; IP and ARP traffic are dropped with `nftables` rules.
- An isolated network namespace provides proxy ARP and local fake DNS/TCP endpoints, but has no route out.
- The traffic sink drops privileges before reading clone traffic.
- A throwaway CA can inspect HTTPS inside the clone without adding that CA to the original container.
- `rehearse` compares two unchanged baselines with the changed clone to reduce timer and retry noise.

## Safety limits

A 90-second window cannot observe weekly jobs, and fake web endpoints return `200 {}` rather than real API bodies. Files, database contents, performance, and some protocols are not compared. Reports can still contain hostnames, paths, and the container name even though credentials and message contents are masked. “No difference” is not proof of safety.

The commands and limitations above were cross-checked against the public Ghostboot repository README. They were not executed on a Proxmox host in this environment.

## References

- [Original DEV.to article on Ghostboot](https://dev.to/mealiclay01/ghostboot-rehearsing-proxmox-lxc-updates-inside-a-fake-internet-3h49)
- [Ghostboot repository and quick start](https://github.com/Mealiclay01/ghostboot)
