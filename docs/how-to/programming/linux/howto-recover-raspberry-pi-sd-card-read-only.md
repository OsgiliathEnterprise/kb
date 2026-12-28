---
title: Recover Raspberry Pi SD Card Files Without Writing to the Card
diataxis: How-to Guide
domain: programming
topic: linux
source: DEV.to Tech News
source_url: https://dev.to/ricco020/raspberry-pi-sd-card-wont-boot-get-your-files-back-without-touching-the-card-534
date: '2026-12-27'
keywords:
- knowledge-base
- linux
- programming
- how-to
---
# Recover Raspberry Pi SD Card Files Without Writing to the Card

Use this procedure when a Raspberry Pi OS card no longer boots and the goal is to preserve `/home` and configuration files before reflashing. The key rule is to **image first and perform all subsequent work on the image**.

## 1. Stop using the card

Power off the Pi and remove the card. Do not keep rebooting it: boot attempts can write logs and increase damage. Use a Linux machine or live USB with a USB card reader.

A Raspberry Pi OS card normally has a small FAT boot partition and a larger ext4 root partition. Windows may show only the FAT partition and offer to format the ext4 partition; cancel that prompt.

## 2. Identify and image the card

List block devices and identify the card by its size, not by assuming a device name:

```bash
lsblk
```

Replace `/dev/sdX` below with the confirmed card device. Create an image and a map file on a healthy disk with enough free space:

```bash
sudo ddrescue /dev/sdX pi-card.img pi-card.map
sudo ddrescue -r3 /dev/sdX pi-card.img pi-card.map
```

The map file records read and failed regions and allows a later retry. From this point onward, use `pi-card.img`, not the physical card.

## 3. Attach the image as a loop device

```bash
LOOP=$(sudo losetup -fP --show pi-card.img)
printf '%s\n' "$LOOP"
lsblk "$LOOP"
```

The image may expose a FAT partition such as `/dev/loop0p1` and an ext4 partition such as `/dev/loop0p2`. With the variable form above, those become `${LOOP}p1` and `${LOOP}p2`.

## 4. Check and mount read-only

Check the ext4 filesystem without repairing it:

```bash
sudo fsck.ext4 -n "${LOOP}p2"
```

The `-n` option answers no to repair questions. Do not run a read-write `fsck` on the original failing card.

Mount without replaying the journal:

```bash
sudo mkdir -p /mnt/pi
sudo mount -o ro,noload "${LOOP}p2" /mnt/pi
```

Copy `/mnt/pi/home` and the relevant files from `/mnt/pi/etc` to another disk, then verify that the copies open.

## 5. If the filesystem will not mount

Use content-signature carving as a fallback:

```bash
photorec pi-card.img
```

PhotoRec can recover file contents but loses original filenames and directory structure. It is slow on large cards.

## 6. Clean up and reflash

```bash
sudo umount /mnt/pi
sudo losetup -d "$LOOP"
```

Only after the data is safe, reflash the card or use a new card with Raspberry Pi Imager. Restore `/home` files and selectively restore changed `/etc` configuration files rather than replacing the whole directory. Repeated corruption can indicate a worn card or insufficient power; replace the card and use a suitable power supply.

![Read-only Raspberry Pi SD recovery workflow](raspberry-pi-sd-recovery.svg)

## References

- [Raspberry Pi SD card recovery guide (DEV.to)](https://dev.to/ricco020/raspberry-pi-sd-card-wont-boot-get-your-files-back-without-touching-the-card-534)
- [Corrupted SD card recovery, Raspberry Pi section](https://www.save-my-disk.com/en/blog/corrupted-sd-card-recovery-2026#raspberry-pi-sd-card-what-changes)
