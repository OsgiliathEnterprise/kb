---
title: Use Mozilla's unified Firefox installer on Linux
diataxis: How-to Guide
domain: programming
topic: linux
source: Developpez
source_url: https://linux.developpez.com/actu/390438/Mozilla-lance-un-script-universel-permettant-d-installer-le-navigateur-web-Firefox-sur-n-importe-quelle-distribution-Linux/
date: '2026-12-24'
keywords:
- knowledge-base
- linux
- programming
- how-to
---
# Use Mozilla's unified Firefox installer on Linux

Mozilla's new installer is intended to replace separate repository, signing-key, and language-pack setup steps. The documented entry point is:

```shell
curl https://linux.firefox.com | sh
```

Run without arguments to auto-detect the system and choose a default method. The reported fallback order is Mozilla's APT repository on Debian/Ubuntu derivatives, an RPM repository on Fedora/openSUSE/Red Hat derivatives, Snap, Flatpak, and finally Mozilla's tar archive. Use `--install-method` to override the automatic choice.

The installer can also configure automatic updates, select Firefox ESR, Beta, Developer Edition, or Nightly, and install a language pack matching the system locale or a requested language. Not every package format supports every channel; the script reports unavailable combinations. Mozilla says the script is signed with the same release key used for Firefox on Linux.

## Safety check

A `curl | sh` entry point still executes remote code. For a production machine, fetch and inspect the script and verify its signature before execution rather than treating the one-liner as inherently safe. Also check which package format you actually selected, because channel and language-pack support differs between APT/RPM, Snap, Flatpak, and tar.

## Profile migration and key verification

When switching from Snap or Flatpak to a Mozilla repository, Mozilla says to import the existing profile with Sync or copy the old profile files after closing all Firefox instances; `firefox -P` selects a profile. For APT setups, verify Mozilla's published signing-key fingerprint `35BAA0B33E9EB396F59CA838C0BA5CE6DC6315A3` before adding the repository.

## References

- [Developpez coverage of the installer](https://linux.developpez.com/actu/390438/Mozilla-lance-un-script-universel-permettant-d-installer-le-navigateur-web-Firefox-sur-n-importe-quelle-distribution-Linux/)
- [Mozilla announcement linked by the article](https://www.firefox.com/en-US/blog/install-firefox-on-linux/)
- [Mozilla support: Install Firefox on Linux](https://support.mozilla.org/en-US/kb/install-firefox-linux)
