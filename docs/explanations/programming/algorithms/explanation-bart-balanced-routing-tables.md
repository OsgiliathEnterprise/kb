---
title: 'BART: balanced routing tables for longest-prefix matching'
diataxis: Explanation
domain: programming
topic: algorithms
source: HackerNews
source_url: https://gaissmai.github.io/bart/
date: '2026-12-26'
keywords:
- knowledge-base
- algorithms
- programming
- explanations
---
# BART: balanced routing tables for longest-prefix matching

BART (Balanced Routing Tables) is a Go package for storing millions of CIDR prefixes and finding the most specific prefix containing an IP address. It is useful for ACLs, routing information bases, and forwarding information bases. The guide applies to BART v0.32.0 and later.

## Data structure and lookup

BART is a multibit trie with an 8-bit stride, derived from Knuth's Allotment Routing Table (ART). Each node uses a 256-bit bitset and bit operations such as `POPCNT`, `LZCNT`, and `TZCNT`. Popcount compression, leaves and fringes, and internal path compression reduce memory use; the structure depends on the stored prefixes rather than update order.

![BART longest-prefix lookup](bart-balanced-routing-tables.svg)

A lookup walks the address through the trie while retaining the deepest node whose prefixes cover the current octet. A leaf or fringe can end the search immediately; otherwise the best covering prefix supplies the longest-prefix match. There is no stack or backtracking in the documented lookup path.

## Table variants and concurrency

- `bart.Table[T]` stores a payload with each prefix.
- `bart.Lite` stores no payload and is a thin wrapper around `Table[struct{}]`, suitable for ACLs and prefix sets.
- `bart.Frozen[T]` and `bart.LiteFrozen` are immutable copies intended for read-heavy forwarding tables.

Persistent updates build copy-on-write snapshots and publish them through an atomic pointer, allowing lock-free readers. In-place `Insert` and `Delete` require a lock shared by readers and writers. Snapshots share stored values: a value containing a pointer, slice, or map must not be mutated in place when other snapshots exist.

A minimal ACL looks like this:

```go
allowList := new(bart.Lite)
allowList.Insert(netip.MustParsePrefix("192.168.0.0/16"))
allowList.Insert(netip.MustParsePrefix("2001:db8::/32"))

allowed := allowList.Contains(netip.MustParseAddr("192.168.1.100"))
```

For performance-sensitive builds, select the CPU feature level explicitly, for example `GOAMD64=v3 go build` or `GOARM64=v8.2,lse go build`.

## Source-reported measurements

The guide measured a full Internet routing-table snapshot on an AMD EPYC 9275F virtual machine. It reported about 29 bytes per IPv4 prefix for `Table[*T]` and 19 bytes for `Lite`; the full IPv4 table was described as 20 MiB with `Lite` instead of 29 MiB. Warm-cache matched `Lookup` times were 17.5 ns for IPv4 and 36.7 ns for IPv6. The package documentation also describes frozen-table matched lookups as about 30% faster for IPv4 and 25% faster for IPv6 in caches. These are source-reported benchmark results, not measurements rerun for this note.

## Related KB note

- Autonomous systems and BGP routing provides networking context; this note focuses on the in-memory prefix data structure.

## References

- [How BART works — original guide](https://gaissmai.github.io/bart/)
- [BART package documentation on Go.dev](https://pkg.go.dev/github.com/gaissmai/bart)
- [gaissmai/bart repository](https://github.com/gaissmai/bart/)
