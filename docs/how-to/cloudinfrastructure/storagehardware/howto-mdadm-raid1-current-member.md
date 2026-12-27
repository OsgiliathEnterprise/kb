---
title: Identify the current member of a Linux RAID 1 mirror with mdadm Events
diataxis: How-to Guide
domain: cloud-infrastructure
topic: storage-hardware
source: DEV.to Tech News
source_url: https://dev.to/ricco020/which-raid-1-disk-is-current-mdadm-events-vs-a-stale-mirror-tested-on-loop-devices-22ia
date: '2026-12-27'
keywords:
- knowledge-base
- storage-hardware
- cloud-infrastructure
- how-to
---
# Identify the current member of a Linux RAID 1 mirror with mdadm Events

When one disk of a Linux software RAID 1 mirror drops out, the surviving array can keep writing while the removed member retains an older filesystem. Before recovery, determine which member is current; both can mount and look healthy.

> **Safety:** reproduce the lab only with image files and loop devices. Never use `--create`, `--force`, or a rebuild on original disks to resolve a mismatch. The commands below are from the source article and were not executed locally for this note.

## 1. Record superblock evidence from every member

Run `mdadm --examine` on each member and record:

- `Events`
- `Update Time`
- `Array State`
- `Device Role`

In the article's loop-device lab, member A had **Events 7** after later writes while member B remained at **Events 1**. B still reported `Array State : AA`, because that value described the array when B last wrote. The higher Events count identified the current member; `Array State` alone did not.

Do not rely on timestamps alone. Use Events as the primary signal and treat Update Time as supporting evidence.

## 2. Reproduce safely with loop images

The source lab uses two 128 MB image files:

```bash
truncate -s 128M a.img b.img
A=$(losetup -f --show a.img)
B=$(losetup -f --show b.img)
mdadm --create /dev/md127 --level=1 --raid-devices=2 \
  --metadata=1.2 --run --assume-clean "$A" "$B"
mkfs.ext4 -q /dev/md127 && mount /dev/md127 mnt
echo "version 1 (both members)" > mnt/report.txt
sync

mdadm /dev/md127 --fail "$B"
mdadm /dev/md127 --remove "$B"
echo "version 2 (written after B left)" > mnt/report.txt
echo new > mnt/after.txt
sync
umount mnt
mdadm --stop /dev/md127
```

This simulates writes continuing on the survivor after B leaves the array.

## 3. Mount copies read-only

Image and copy each member before assembling it alone:

```bash
ddrescue -f a.img a-copy.img a.map
L=$(losetup -f --show -r a-copy.img)
mdadm --assemble --readonly --run /dev/md126 "$L"
mount -o ro,noload /dev/md126 mnt
```

In the lab, A alone contained `version 2` and the later `after.txt`; B alone contained `version 1` and lacked `after.txt`. When both copies were assembled together, mdadm used A and left the stale member out because its Events count was lower.

## Practical recovery rules

1. Compare Events, Update Time, Array State, and Device Role before any other action.
2. Treat the highest Events count as the normal indicator of the current member.
3. Work on images, not originals; use read-only loop devices, read-only assembly, and `ro,noload` mounting.
4. Do not force assembly or start a resync in the wrong direction; that can overwrite newer data.
5. Stop and consider a professional lab if disks click, grind, or show growing read errors.
6. Remember that a mirror is not a backup: deletion or corruption written while both members were synchronized exists on both.

## References

- [RSS article: mdadm Events versus a stale RAID 1 mirror](https://dev.to/ricco020/which-raid-1-disk-is-current-mdadm-events-vs-a-stale-mirror-tested-on-loop-devices-22ia)
- [RAID 1 recovery guide linked by the article](https://www.save-my-disk.com/en/blog/raid-1-recovery-2026)
