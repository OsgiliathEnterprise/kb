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

Run without arguments to auto-detect the system and choose a default method. The fallback order is Mozilla's APT repository on Debian/Ubuntu derivatives, an RPM repository on Fedora/openSUSE/Red Hat derivatives, Snap, Flatpak, and finally Mozilla's tar archive. Use `--install-method <apt|rpm|flatpak|snap|tarball>` to override the automatic choice.

The script also supports `--channel <release|beta|devedition|nightly|esr>`, `--lang <locale>` (not supported with Snap), `-y` for non-interactive installation, and `-v` for verbose output. It can configure automatic updates and install a language pack matching the system locale or a requested language. Not every package format supports every channel; for example, Developer Edition is unavailable as Flatpak or Snap, and the script reports unavailable combinations.

## Safety check

A `curl | sh` entry point still executes remote code. Mozilla's script usage recommends downloading it first with `curl --proto '=https' --tlsv1.2 -sSf https://linux.firefox.com/install-firefox.sh -o install-firefox.sh`; inspect the downloaded script and verify its signature before running `sh install-firefox.sh [OPTIONS]`. Also check which package format you actually selected, because channel and language-pack support differs between APT/RPM, Snap, Flatpak, and tar.

## Profile migration and key verification

When switching from Snap or Flatpak to a Mozilla repository, Mozilla says to import the existing profile with Sync or copy the old profile files after closing all Firefox instances; `firefox -P` selects a profile. Keep the key roles distinct: the APT **repository** signing-key fingerprint published in Mozilla's support guide is `35BAA0B33E9EB396F59CA838C0BA5CE6DC6315A3`, while the installer script identifies `14F26682D0916CDD81E37B6D61B7B526D98F0353` as the release key used for Firefox tarballs and RPM packages. Do not use the APT repository fingerprint to verify the installer script or Mozilla release tarballs.

## References

- [Mozilla installer script source and option usage](https://linux.firefox.com/)
- [Developpez coverage of the installer](https://linux.developpez.com/actu/390438/Mozilla-lance-un-script-universel-permettant-d-installer-le-navigateur-web-Firefox-sur-n-importe-quelle-distribution-Linux/)
- [Mozilla announcement linked by the article](https://www.firefox.com/en-US/blog/install-firefox-on-linux/)
- [Mozilla support: Install Firefox on Linux](https://support.mozilla.org/en-US/kb/install-firefox-linux)
