---
title: 'The P-256 Break Rumors of December 2026: What Is Actually Known, What Is Scenario,
  and How to Think About Uncertainty'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: HackerNews
source_url: https://www.int08h.com/post/how-cooked-are-your-keys/
date: 2026-12-06
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# The P-256 Break Rumors of December 2026: What Is Actually Known, What Is Scenario, and How to Think About Uncertainty

The companion notes in this folder cover *what to do* (migration timelines, right answers, key upgrades). This note covers the harder question: **what is actually known about the break itself** as of early December 2026 — and how to reason productively when the only public artifacts are statements, not papers.

## The primary source: what Anthropic and OpenAI actually admitted (Dec 5 joint statement)

The first on-the-record account from the two labs whose researchers triggered the news cycle states only the following:

- Researchers at **both labs, testing unreleased models, separately found weaknesses in some internet cryptography**. The weaknesses are "in the underlying mathematics and have always existed" — i.e., **classical** cryptanalysis advances, not quantum.
- The findings **do not affect NIST's post-quantum standards** ("the new standards rely on different math principles that do not share the same weaknesses") and are "not an immediate threat to the public".
- They are **unrelated to Anthropic's published lattice-cryptography papers** (the `formal-math/lattices` work) — the public lattice papers are not the leak.
- Both labs reported the findings to the US government, referred to in the **December 2 NSA/CISA/ONCD announcements**.
- **No methods, no exact discovery timelines will be published**; access to findings is restricted, security around the most capable models is tightened, and commercial/internal models get new safeguards against aiding attacks on widely used cryptography.
- Both companies **accelerated their own migrations "from several years out" to the first half of 2027**, critical systems earlier.

That is the entire on-record signal. Everything else is inference — including which curves.

## The one-week timeline (as assembled by int08h)

| Date (2026) | Event | Signal |
| --- | --- | --- |
| Nov 30 | The Information: OpenAI CRO **Mark Chen** tells researchers to stop using internal AI on **integer factorization, discrete logarithms, lattice problems, Boolean satisfiability**; a breakthrough could "melt the internet" | Labs knew the capability before any advisory |
| Dec 2 | NSA/NSSA "immediate transition to post-quantum" advisory; coordinated statements from Anthropic, OpenAI, Google, Amazon, Cloudflare | First coordinated disclosure choreography |
| Dec 2 | Cloudflare CEO Matthew Prince: the new standards "maybe more appropriately called **post-AI**... standards" | Reframed a quantum story as an AI story |
| Dec 3 | **Chrome** announces distrust of P-256 CA keys (March 15, 2027); **Let's Encrypt** recommends P-384 / RSA-3072 client defaults, ML-DSA Merkle-Tree certs ~Feb 2027; **OpenSSH** changes `ssh-keygen` default from Ed25519 to **ECDSA P-384**; UK NCSC confirms a *separate* discovery from Anthropic's lattice work; NBC source anonymously names **P-256 and Curve25519** | Operational reactions imply more than "no immediate threat" |
| Dec 3-4 | Schneier: "I just heard from a reliable source that ECC P-256 was broken... other things are safe (for now)"; Nick Rogers conjectures **~256-bit subgroup orders** as the common thread, estimates **2^64–2^85** work | Community consensus: P-256 offers *significantly less* than 128-bit security |

Note the pattern: **every operator reaction (Chrome, OpenSSH, Let's Encrypt) moves *before* any paper exists.** That is what makes the "no immediate and widespread threat" language hard to take at face value — you don't re-default `ssh-keygen` on reassurance alone.

## Break taxonomy: "little-b break" vs "big-B Break"

"Broken" is not one event. The gap between the two ends is ~60 bits and decides everything about urgency:

- **little-b break**: work factor cut, e.g. 2^128 → 2^98 (a billionfold speedup). Bad, but survivable — you still have time to migrate. A 2^64–2^85 conjectural estimate for P-256 sits here: beyond commodity brute force today, but inside reach of a nation-state, which matches "immediate for intelligence targets, not for the public".
- **big-B Break**: total practical collapse — the reference example is **SIKE**, designed at ~2^256 NIST security, killed by Castryck–Decru on a laptop in hours. If any deployed curve is in big-B territory, it is emergency territory.

As of this writing **no public paper places P-256 at the big-B end** — but no public paper exists at all.

## The severity ladder: what does the attack need as input?

The single most decision-relevant unknown is what the attack consumes besides the public key. Rank the scenarios:

1. **Public key only, per-target** — any deployed P-256 cert/key is individually at risk at the stated work factor. Migrate everything exposed.
2. **A pile of signatures from one device** (fault/nonce-style classical attacks) — the target is a specific signer/HSM, not every key with that domain parameter. Exposure is concentrated in high-value devices; rotation matters less than device protection.
3. **A giant precomputed table built once** — a fixed domain-parameter threat (think Logjam): everyone using the standard curve is downgraded to the table's cost; custom curves remain strong. Explains why P-384 (different parameters) holds.
4. **Nothing extra, and it generalizes to Curve25519 and pairings** — the "head for the bunkers" case. One anonymous NBC source named Curve25519 alongside P-256; if this generalizes, ECC everywhere (TLS, SSH, PGP, Signal's classical layer) is affected. Currently the least-supported scenario.

Unanswered by any public source: impact on **ECC built on top of ECDLP assumptions** — FROST threshold signatures, VOPRFs, VRFs, BLS signatures, pairing-based schemes. If the advance is on the discrete-log side generally, these inherit the damage.

## What appears safe, and what is only "safe-ish"

- **NIST PQC standards (ML-KEM, ML-DSA, SLH-DSA)**: explicitly unaffected — different math (lattices/hashes), and ironically endorsed by the same statement.
- **P-384**: holding (it is the *new OpenSSH default*). Koblitz & Menezes asked in 2015 why larger curves resist what breaks P-256 — this week suggests there is finally an answer, and it concerns ~256-bit subgroup orders.
- **RSA-2048/3072**: no evidence of impact so far, though the OpenAI research-restriction list included integer factorization — caution, not alarm. Let's Encrypt's P-384/RSA-3072 recommendation reflects exactly this "hedge across both families" stance.
- **Symmetric crypto (AES, SHA)**: nothing suggests impact; Grover-era advice (double key sizes where cheap) still stands.

## Epistemic hygiene: reading NSA-speak and vagueposting

Two analytical tools worth internalizing (netmeister; Wired's Kernel Panic):

- **Parse conjunctive reassurance literally.** "Not an *immediate and widespread* threat" permits an **immediate-but-not-widespread** threat — e.g., state actors can now target *specific* long-lived P-256 deployments at feasible cost. For your threat model, "immediate for a narrow target class" can be actionable even when "widespread" is false. "Immediate" in a world of years-long supply-chain rollouts has a different clock than "immediate" for a SaaS deploy.
- **The embargo itself is the message.** Cryptographers with actual knowledge went silent after the joint statements (read-in). Reassurance + secrecy is mutually undermining: every "don't panic" amplifies "panic" (illusory-truth effect), and the gagged-but-acting companies (Chrome, OpenSSH) tip their hands. The critique: naming *which* algorithms are at risk, even with details embargoed, would let every org prioritize against *its own* threat model — the demand is disclosure of the risk locus, not the attack.
- Keep the operational invariant: **"Cryptography is typically bypassed, not penetrated."** Whatever the curve news, phishing, exposed panels, unpatched services, and key-management failures will out-rank P-256 in your actual incident list. Schedule the migration; don't cancel the patch Tuesday.

## What to do (short version — details in sibling notes)

1. Inventory long-lived P-256/Ed25519 keys (see the SSH/PGP how-to in `../ssh/`).
2. For new keys where supported: OpenSSH ≥ new default (ECDSA P-384) or hybrid `mldsa44-ed25519`; TLS: X25519MLKEM768 + ML-DSA where feasible.
3. Track Chrome's **March 15, 2027** P-256 CA distrust as the external deadline.
4. Do **not** act on "RSA is dead" / "ECC is fully broken" variants until a paper exists — the concrete, attributed record stops at "P-256 probably offers significantly less than 128 bits; extent unknown".

## Diagram

Attack-severity ladder: which input the unknown attack requires vs. consequence.

![Attack severity ladder](explanation-p256-break-what-is-known-december-2026.svg)

## References

- [Yes, P-256 is probably cooked — int08h (Dec 4, 2026; timeline, break taxonomy, appendix of reactions)](https://www.int08h.com/post/how-cooked-are-your-keys/)
- [Joint statement from Anthropic and OpenAI on recent advances in cryptography (Dec 5, 2026 — primary source)](https://www.anthropic.com/news/joint-statement-cryptography)
- [Secret Elliptic Curveballs — netmeister (Dec 5, 2026; embargo critique, conjunctive-language parsing)](https://www.netmeister.org/blog/curveballs.html)
- [Vagueposting Is Fueling AI-Related Encryption Panic — Wired Kernel Panic](https://www.wired.com/story/ai-vagueposting-is-fueling-encryption-panic/)
- Related in this vault: [Post-quantum migration deadlines (Dec 2026)](../tlsssl/explanation-post-quantum-migration-deadlines-december-2026.md), [Post-Quantum Right Answers for December 2026](explanation-pqc-right-answers-december-2026-tls-signatures.md), [How to Find and Upgrade SSH and PGP Keys](../../../how-to/securityprivacy/ssh/howto-upgrade-ssh-pgp-keys-p256-ed25519-post-quantum.md)
