---
title: Migrate BIND from auto-dnssec to dnssec-policy without unexpected key rollover
diataxis: How-to Guide
domain: security-privacy
topic: dns-security
source: HackerNews
source_url: https://www.ralfj.de/blog/2026/12/22/dnssec.html
date: '2026-12-26'
keywords:
- knowledge-base
- dns-security
- security-privacy
- how-to
---
# Migrate BIND from auto-dnssec to dnssec-policy without unexpected key rollover

Ralf's case study shows why replacing `auto-dnssec maintain;` with `dnssec-policy default;` can break an existing signed zone. The built-in default policy can generate fresh keys and stop using the old keys; if the registrar still has the old DS record, validation fails.

ISC documentation confirms that `auto-dnssec` was removed in the BIND 9.19 development line in favor of `dnssec-policy`. The default policy uses a single ECDSAP256SHA combined signing key, enables CDS/CDNSKEY, and normally enables inline signing.

![BIND DNSSEC policy migration](bind-dnssec-policy-migration.svg)

## Safe migration procedure

1. **Inspect current keys and rollover state:**

   ```bash
   dig +multi DNSKEY example.com
   ```

   KSK records have flags 257 and ZSK records 256. Two keys of the same type and algorithm can indicate an active rollover; wait for it to finish before migrating.

2. **Choose a policy that matches the existing keys.** Do not blindly select `default`. If the zone uses another algorithm or separate KSK/ZSK keys, create a `dnssec-policy` that preserves that strategy. An immediate policy mismatch can start a rollover.

3. **Provide the required signing mode.** Secure zones need dynamic updates or `inline-signing`. The default policy enables inline signing and publishes CDS/CDNSKEY information.

4. **Reload and inspect before changing the parent.** Verify the resulting DNSKEY, CDS, and CDNSKEY records and follow the policy's KSK rollover timings. Submit a new DS to the parent only when the corresponding keys are ready; do not assume that a local configuration change updates the registrar automatically.

5. **Test end-to-end validation.** Check both the child zone and the parent delegation. If old keys must remain in use, use an explicit matching policy and an automated parent-DS update mechanism rather than relying on the built-in default.

Related vault material: [DNSSEC CDS/CDNSKEY consistency check](../../../examples/securityprivacy/dnssecurity/example-dnssec-cds-cdnskey-consistency-check-stdlib-python.md).

## References

- [Ralf's Ramblings: why ralfj.de lost DNSSEC](https://www.ralfj.de/blog/2026/12/22/dnssec.html)
- [ISC KB: DNSSEC Key and Signing Policy and migration strategies](https://kb.isc.org/docs/dnssec-key-and-signing-policy)
