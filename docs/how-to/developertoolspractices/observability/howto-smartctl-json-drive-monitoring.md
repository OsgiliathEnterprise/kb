---
title: Monitor Five SMART Counters With smartctl JSON and Python
diataxis: How-to Guide
domain: developer-tools-practices
topic: observability
source: DEV.to Tech News
source_url: https://dev.to/ricco020/read-the-5-smart-counters-that-matter-with-smartctl-json-and-30-lines-of-python-4fbp
date: '2026-12-25'
keywords:
- knowledge-base
- observability
- developer-tools-practices
- how-to
---
# Monitor Five SMART Counters With smartctl JSON and Python

`smartctl -H` gives a single vendor-threshold verdict. A drive can report `PASSED` while raw counters are already increasing. The following procedure watches five ATA attributes and the corresponding NVMe health fields, and returns a non-zero status when a watched value is non-zero.

## Watched attributes

| ID | `smartctl` name | Meaning |
|---|---|---|
| 5 | `Reallocated_Sector_Ct` | sectors permanently moved to spares |
| 187 | `Reported_Uncorrect` | errors the drive could not correct |
| 188 | `Command_Timeout` | commands that timed out |
| 197 | `Current_Pending_Sector` | sectors currently on probation |
| 198 | `Offline_Uncorrectable` | sectors that failed an offline scan |

For NVMe, the script checks `media_errors`, `critical_warning`, and `available_spare` falling below `available_spare_threshold`.

## Script

Save this as `smart_check.py`:

```python
#!/usr/bin/env python3
import json
import sys

WATCH = {
    5: "Reallocated_Sector_Ct",
    187: "Reported_Uncorrect",
    188: "Command_Timeout",
    197: "Current_Pending_Sector",
    198: "Offline_Uncorrectable",
}


def check(report):
    nvme = report.get("nvme_smart_health_information_log")
    if nvme is not None:
        bad = {
            key: nvme.get(key, 0)
            for key in ("media_errors", "critical_warning")
            if nvme.get(key, 0)
        }
        spare = nvme.get("available_spare")
        threshold = nvme.get("available_spare_threshold", 0)
        if spare is not None and spare < threshold:
            bad["available_spare"] = spare
        return bad

    table = report.get("ata_smart_attributes", {}).get("table", [])
    return {
        f"{row['id']} {WATCH[row['id']]}": row["raw"]["value"]
        for row in table
        if row["id"] in WATCH and row["raw"]["value"] > 0
    }


if __name__ == "__main__":
    report = json.load(sys.stdin)
    status = report.get("smartctl", {}).get("exit_status", 0)
    if status & 0b11:
        sys.exit("smartctl could not read the device (exit bits 0-1 set)")
    bad = check(report)
    for name, value in bad.items():
        print(f"WARN {name} = {value}")
    if bad:
        print("Copy your data first.")
    else:
        print("OK: none of the watched counters is above zero")
    sys.exit(1 if bad else 0)
```

## Run it

```bash
sudo smartctl --json -a /dev/sda | python3 smart_check.py
sudo smartctl --json -a /dev/nvme0 | python3 smart_check.py
```

The script prints each watched value above zero and exits `1` when any warning is present. A clean report exits `0`. If `smartctl` could not read the device, the script reports that instead of treating the result as healthy.

The script was tested against an ATA fixture with attributes 197 and 198 set to 8 (both warnings and exit `1`) and a clean NVMe fixture (OK and exit `0`).

## Respond safely

1. Stop writing to the drive; further writes can land on a weak area.
2. Copy the data off first. If reads fail, clone to an image on another drive with GNU `ddrescue` and work from the image.
3. Run a long self-test only after preserving the data: `smartctl -t long` reads every sector and can stress a weak drive.

A non-zero value for attribute 197 is an early warning, not proof that the drive is dead. A clean result also does not prove health; it only means these watched counters did not trigger.

## Caveats

- On some Seagate models, attribute 188 packs several counters into one raw value. If it looks implausible, inspect it with `smartctl -v 188,raw16 -A /dev/sda` before drawing conclusions.
- The article cites Backblaze statistics for these attributes, but those figures are not needed for the mechanical check and should be treated as source-specific context rather than a universal failure threshold.

## Related notes

- `explanation-silent-job-failure-success-signals-vs-outcome-checks.md` — monitoring must check the actual outcome, not just a command's success signal.

## References

- [DEV.to: Read the 5 SMART counters that matter with smartctl --json and 30 lines of Python](https://dev.to/ricco020/read-the-5-smart-counters-that-matter-with-smartctl-json-and-30-lines-of-python-4fbp)
- [smartctl manual](https://man7.org/linux/man-pages/man8/smartctl.8.html)
