---
title: How to Extract PPPoE Credentials from an ISP Router to Run Your Own Router
diataxis: How-to Guide
domain: networking
topic: home-networking
source: HackerNews
source_url: https://xetera.dev/article/finding-your-isp-routers-credentials
date: 2026-12-02
keywords:
- knowledge-base
- home-networking
- networking
- how-to
---
# How to Extract PPPoE Credentials from an ISP Router to Run Your Own Router

Some ISPs will not disclose the PPPoE username/password of the router they hand you — even to their own field technicians. If your connection is **PPPoE** (common on fiber/FTTB deployments; DOCSIS cable can usually just be bridged), you can recover the credentials by sitting between the ISP router and the network and letting it authenticate against *your* PPPoE server.

## Background: what you are intercepting

- On fiber, the ONT authenticates the physical link; the ISP then does **PPPoE session authentication** on top, with a username/password — often MAC-bound (the ISP rejects devices it did not issue).
- A specific **VLAN tag** is usually required. Some ISPs even use VLAN ID 0, which is outside the valid 802.1Q range and must be set by hand-editing config files on some appliances.
- After PPPoE discovery, PPP authenticates via:
  - **CHAP** — challenge-response handshake (salted, but MD5/DES-based; crackable with modern hardware if you know the password pattern).
  - **PAP** — plaintext credentials sent in the clear ("yells all of its secrets into the void"). If the router uses PAP, the username and password appear directly in the capture.

## Procedure (manual)

1. **Connect the ISP router to a machine you control** (e.g., a pfSense box), not the other way around. You need a PPPoE server on your side — without one the router only ever emits discovery packets into the void.
2. **Start capturing before powering the router on.** From a machine with SSH access to the capture host:

   ```bash
   wireshark -k -i <(ssh root@10.0.0.1 tcpdump -i igc3 -U -w -)
   ```

3. **Power the ISP router on** and watch the PPPoE discovery exchange (routers typically retry every ~30 s):
   - `PADI` — router broadcasts looking for a server
   - `PADO` — server offer (AC name, session cookie)
   - `PADR` — router requests a session
   - `PADS` — server confirmation; PPP configuration negotiation begins
   - `PADT` — termination
4. **Read the authentication request.** When your (fake) server responds, the router sends an `Authenticate-Request`. Extract:
   - the **PPPoE username/password** (plaintext under PAP; a CHAP hash to crack otherwise),
   - the **MAC address** from the Ethernet frame,
   - the **VLAN ID** from the 802.1Q tag.
5. **Configure your own router:**
   - Create the VLAN with the captured tag and attach it to the WAN interface (pfSense: Interfaces → Assignments; VLAN ID 0 requires manual config editing).
   - Set the PPPoE credentials on WAN.
   - Spoof/clone the captured MAC address on the WAN interface if the ISP is MAC-bound.

## CHAP password patterns (Turkish ISPs, from the author's experiments)

- Superonline: digits only, `[0-9]{10}`
- Turk Telekom: lowercase alphanumerical, `[0-9a-z]{10}`

Both spaces are crackable in well under a day on modern GPUs once you know the pattern.

## Automated option

The author open-sourced **router-freedom**, a desktop app that pretends to be a PPPoE server, performs the full handshake, and extracts all required variables automatically: [github.com/xetera/router-freedom](https://github.com/xetera/router-freedom).

## Security note

PAP/CHAP over PPPoE is weak by modern standards (MD5/DES), but exploiting it requires physical access to the router, so real-world hijack reports are scarce. Still: this is your own ISP line and your own credentials — do not capture or reuse them on networks you don't control.

## Diagram

![PPPoE discovery and authentication sequence](diagram-pppoe-discovery-sequence.svg)

## References

- [How to find your ISP username and password (PPPoE) — Xetera](https://xetera.dev/article/finding-your-isp-routers-credentials)
- [router-freedom on GitHub](https://github.com/xetera/router-freedom)
