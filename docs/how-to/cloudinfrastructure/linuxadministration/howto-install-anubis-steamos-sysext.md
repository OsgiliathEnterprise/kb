---
title: Install Anubis on SteamOS with a systemd system extension
diataxis: How-to Guide
domain: cloud-infrastructure
topic: linux-administration
source: HackerNews
source_url: https://xeiaso.net/blog/2026/anubis-steam-deck/
date: '2026-12-31'
keywords:
- knowledge-base
- linux-administration
- cloud-infrastructure
- how-to
---
# Install Anubis on SteamOS with a systemd system extension

SteamOS keeps `/usr` read-only and updates through A/B image slots. The source procedure avoids unlocking the filesystem: it layers Anubis as an EROFS system extension under `/var/lib/extensions`, then lets `systemd-sysext` merge it with OverlayFS.

![Anubis system extension on SteamOS](anubis-steamos-sysext.svg)

## Procedure from the article

1. **Create the extension directory and install the Anubis image.** The article uses Anubis v1.29.1:

   ```bash
   sudo mkdir -p /var/lib/extensions
   wget https://github.com/TecharoHQ/anubis/releases/download/v1.29.1/anubis_1.29.1_amd64_sysext.raw
   sudo install -m 0644 anubis_1.29.1_amd64_sysext.raw /var/lib/extensions/
   sudo systemd-sysext refresh --always-refresh=true
   command -v anubis
   ```

2. **Configure the main Anubis instance.** The example downloads `botPolicies.yaml` and writes `/etc/anubis/main.env` with `BIND=:8239`, `DIFFICULTY=4`, `POLICY_FNAME=/etc/anubis/main.botPolicies.yaml`, and `TARGET=http://localhost:3000`. Change the target to the actual application port.

3. **Start and verify the service:**

   ```bash
   sudo systemctl daemon-reload
   sudo systemctl start anubis@main.service
   systemctl is-active anubis@main.service
   curl -i 'http://[::1]:8239/'
   sudo journalctl -fu anubis@main.service
   ```

4. **Handle boot ordering.** Because the service unit exists only inside the extension, the article adds an `ExecStartPost=/usr/bin/systemctl --no-block start anubis@main.service` drop-in to `systemd-sysext.service`. After a reboot, check `systemd-sysext status`, `systemctl is-active anubis@main.service`, and the public URL.

5. **Remove it cleanly:** stop the service, remove the drop-in and extension image, then run `sudo systemd-sysext refresh --always-refresh=true`. Back up `/etc/anubis` first.

## Safety and scope

The author warns not to run these `systemd-sysext` commands on a normal mutable Linux system: doing so can make `/usr` appear immutable and confuse the package manager. These commands were not executed on a Steam Deck during this KB update; verify the extension signature and current Anubis release before deployment.

## References

- [Original article: How to install Anubis on SteamOS](https://xeiaso.net/blog/2026/anubis-steam-deck/)
- [Anubis v1.29.1 release](https://github.com/TecharoHQ/anubis/releases/tag/v1.29.1)
- [systemd-sysext manual](https://www.freedesktop.org/software/systemd/man/latest/systemd-sysext.html)
