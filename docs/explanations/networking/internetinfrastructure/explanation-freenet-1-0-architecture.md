---
title: 'Freenet 1.0: Decentralized Application and Storage Architecture'
diataxis: Explanation
domain: networking
topic: internet-infrastructure
source: Developpez
source_url: https://web.developpez.com/actu/390550/Freenet-1-0-est-disponible-l-initiative-vise-a-creer-une-alternative-decentralisee-au-web-tout-en-promettant-une-experience-similaire-a-la-traditionnelle/
date: 2026-12-28
keywords:
- knowledge-base
- internet-infrastructure
- networking
- explanations
---
# Freenet 1.0 architecture

Freenet 1.0 is described as a decentralized, globally shared key-value store in which participating computers contribute storage, bandwidth, and computation. The release announcement and coverage provide several concrete architectural details.

## Implementation and application model

- The core is written in Rust (`freenet-core`, reported as about 666,000 lines) and uses the Wasmer execution engine for portable applications.
- Application state is governed by contracts: WebAssembly programs that define how peers validate and merge concurrent data. The coverage compares their idempotent-commutative-monoid approach with CRDT-style state synchronization, without requiring a global consensus or cryptocurrency.
- Delegates run privately on the user's device to handle secret keys and sensitive actions.
- The internal Atlas directory reported more than 180 applications and publications, including River messaging, Fora forums, Freebird microblogging, FreeHole file transfer, and freenet-git.

## Network and local interfaces

The network uses a custom encrypted protocol over UDP, default port 31337, with UDP hole punching for NAT traversal and adaptive routing through a virtual ring. The local interface is exposed over HTTP/WebSocket on `127.0.0.1:7509` for browser access.

The release supports Windows, macOS, and Linux on x86_64 and aarch64, plus Docker and Nix. Complete nodes are not officially supported on iOS/Android; mobile applications are considered experimental.

## Operational limits and trust boundaries

The coverage reports that files near the 50 MB maximum can take up to an hour to propagate, and that 10–20% of users behind symmetric NAT firewalls may have connectivity problems. It also notes a design change from default anonymity to modular anonymity, with mixnets or onion routing available per application.

Because nodes automatically store and relay other users' data fragments, content responsibility moves to applications and directories rather than disappearing. This is an architecture summary from the article, not an independent security audit.

## References

- [Original French release coverage](https://web.developpez.com/actu/390550/Freenet-1-0-est-disponible-l-initiative-vise-a-creer-une-alternative-decentralisee-au-web-tout-en-promettant-une-experience-similaire-a-la-traditionnelle/)
- [Freenet project announcement linked in the article](https://x.com/FreenetOrg/status/2136520615938978109)
