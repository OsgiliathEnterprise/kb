---
title: Tracing SkyMall's IPv4 Transfers With ipstory and RIR Logs
diataxis: Example
domain: networking
topic: internet-infrastructure
source: HackerNews
source_url: https://quin.fyi/posts/skymall.html
date: '2026-12-25'
keywords:
- knowledge-base
- internet-infrastructure
- networking
- examples
---
# Tracing SkyMall's IPv4 Transfers With ipstory and RIR Logs

The article introduces `ipstory`, a command-line utility that downloads transfer logs from all five regional Internet registries and stores them in SQLite. It can answer questions about an organization, a CIDR block, or a sequence of transfers.

## Installation and evidence boundaries

The current project README requires Python 3.12+ and [`uv`](https://docs.astral.sh/uv/); it installs with `uv tool install ipstory`. Run `ipstory update` to download the registry transfer files, and optionally `ipstory import-history` for archived legacy logs. The README describes the initial update as roughly 130 MB and the resulting database as roughly 250 MB; both are approximate and version-dependent.

Beyond the basic queries below, the project supports `trace`, `snapshot`, `diff`, `descendants`, `ancestors`, and `whois`. Historical holders are **inferred from registry reports**, not verified registrants, and unknown history is deliberately preserved. `--live` and `whois` use public RDAP lookups and send the queried resource to that service; other queries are local. Read the registry terms before redistributing a database built from their files.

## Reproduce the investigation pattern

```bash
ipstory org Enron
ipstory history 192.189.205.0/24 --live
ipstory transfers --to "Oak Point Partners" --limit 0
ipstory history 204.48.8.0/21 --live
```

For SkyMall, the article reports this timeline for `204.48.8.0/21` (2,048 addresses):

```text
2021-05-11: SKYMALL, LLC -> Oak Point Partners
2021-06-28: Oak Point Partners -> SpaceX Services, Inc.
Current registration: SpaceX Services, Inc.; network SPACEX-STARLINK-IPV4
```

SkyMall filed for bankruptcy in 2015 and Oak Point acquired leftovers in January 2018, but the transfer log entry appeared only in May 2021. The example therefore illustrates why registry history can lag the business event and why `--live` is useful for checking the current registration.

## Read the evidence carefully

- A registry transfer record is not a routing-table entry, proof of current use, or proof that an organization still operates the network.
- Organization-name searches can be ambiguous. The article's University of Texas–Pan American match is explicitly labelled as a possible unrelated organization; use the CIDR and dates to disambiguate.
- The utility's value is the reproducible query pattern: download RIR logs, index them locally, then ask historical and live questions separately.

## References

- [Quin: What happened to SkyMall's IP addresses?](https://quin.fyi/posts/skymall.html)
- [ipstory source repository](https://github.com/trypsynth/ipstory)
- [ipstory README — installation, commands, and output semantics](https://github.com/trypsynth/ipstory)
- [ipstory data sources and registry terms](https://github.com/trypsynth/ipstory/blob/main/docs/DATA_SOURCES.md)
- [ipstory historical reconstruction and uncertainty model](https://github.com/trypsynth/ipstory/blob/main/docs/HISTORY.md)
