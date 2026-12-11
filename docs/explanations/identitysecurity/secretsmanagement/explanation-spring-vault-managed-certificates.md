---
title: Managed Certificates with Spring Vault — Short-Lived TLS Certificates as Configuration
diataxis: Explanation
domain: identity-security
topic: secrets-management
source: Spring Blog
source_url: https://spring.io/blog/2026-12-10/vault-managed-certificates
date: '2026-12-11'
keywords:
- knowledge-base
- secrets-management
- identity-security
- explanations
---
# Managed Certificates with Spring Vault — Short-Lived TLS Certificates as Configuration

Second part of the Spring Blog series on managed secrets (part 1: [Managed Secrets Revisited](https://spring.io/blog/2026-12-04/vault-managed-secrets-revisited)). The core idea: once Let's Encrypt normalized **short-lived credentials**, the old PKI ritual (remember how to convert PEM↔DER, import into trust stores with `keytool`, renew every 1–2 years) becomes untenable at a rotation cadence of days. Spring Vault 4.1 / Spring Cloud Vault 5.1 turn certificate lifecycle into **bean definitions and a few lines of configuration** — "complex-sounding concepts with code that looks boring".

![Managed certificate lifecycle](explanation-spring-vault-managed-certificates.svg)

## From one-shot issuance to managed rotation

The low-level primitives have existed for years — you get a `KeyStore` **once** and are left owning the recurring work (re-request before expiry, update the live server `KeyStore`, do the same for trust material):

```java
VaultCertificateRequest request = VaultCertificateRequest.create("www.acme.com");
VaultCertificateResponse certificateResponse = pkiOperations.issueCertificate("coyote", request);
CertificateBundle bundle = certificateResponse.getRequiredData();
KeyStore keyStore = bundle.createKeyStore("my-alias");
KeyStore trustStore = bundle.createTrustStore();
```

The managed layer splits responsibility in two concepts:

- `ManagedCertificate` — links a certificate request, its Vault **role**, and the consuming code.
- `CertificateContainer` — requests certificates and **schedules rotation ahead of expiry**.

```java
@Configuration
class AppConfig {
    @Bean
    ManagedCertificate myBundle() {
        return ManagedCertificate.issue("my-certificate-name", "coyote",
                VaultCertificateRequest.create("www.acme.com"), certificate -> …);
    }

    @Bean
    ManagedCertificate myCa() {
        return ManagedCertificate.trust("my-trust-anchor-name", "issuer", certificate -> …);
    }
}
```

## Declarative SSL bundles with Spring Cloud Vault

Spring Boot 3.1's `SslBundle` improved SSL configuration, but wiring certificates into the embedded server *and renewing them* needed extra integration. Spring Cloud Vault closes the gap with a configuration-properties `SslBundle` registrar that registers bundles derived from Vault artifacts into Spring Boot's `SslBundleRegistry`:

```yaml
# 1. Enable SSL and wire the bundle name
server.ssl:
    enabled: true
    bundle: coyote-at-acme

# 2. Define the SSL bundle
spring.cloud.vault.ssl.bundle.coyote-at-acme:
    role-name: coyote
    common-name: www.acme.com
```

On startup Vault issues a certificate for `www.acme.com` via the `coyote` role; the embedded web server picks it up by bundle name. Rotation happens before expiry, controlled by `spring.cloud.vault.ssl.lifecycle.expiry-threshold`. No PEM files, no `keytool`, no calendar reminder.

## Trust anchors: trusting your own CA

A certificate from your own CA is unknown to clients unless the parent CA is trusted. Declaring a **trust bundle** needs even less — the bundle contains only that issuer's certificate, and the JDK's default trust store is never touched:

```yaml
spring.http.clients.ssl.bundle: vault-ca

spring.cloud.vault.ssl.trust-bundle.vault-ca:
    issuer: default
```

## Mutual TLS without a "mTLS project"

mTLS collapses to the same bundle mechanics with a different role. Client side:

```yaml
spring.cloud.vault.ssl.bundle.client-cert:
    role-name: client
    common-name: my-mtls.client.local

spring.http.clients.ssl.bundle: client-cert
```

An issued bundle carries its CA chain as trust material next to the client certificate, so one bundle serves both directions of the handshake. Server side adds one line: `server.ssl.client-auth: need`.

The only piece that lives in **Vault** is the CA role's usage flags: a client-cert role is defined as `server_flag=false client_flag=true`. Identity mapping then uses Spring Security X.509, which maps the client certificate's common name to a user:

```java
@Bean
SecurityFilterChain securityFilterChain(HttpSecurity http) {
    return http.x509(Customizer.withDefaults())
            .authorizeHttpRequests(requests -> requests.anyRequest().authenticated())
            .build();
}

@Bean
UserDetailsService userDetailsService() {
    return new InMemoryUserDetailsManager(User.withUsername("my-mtls.client.local")
            .password("").roles("CLIENT").build());
}
```

The full round trip (`clientBuilder.build().get().uri("https://localhost:" + port).retrieve().body(String.class)`) returns a greeting containing the client's certificate CN — neither side handled a key file.

## Beyond the blog post: full bundle surface (reference docs)

The Spring Cloud Vault SSL-bundles reference adds what the blog's minimal example omits:

- **Per-bundle request control**: `bundle.<name>` accepts `ttl`, `common-name` (defaults to the bundle name), `alt-names`, `ip-sans`, `uri-sans`, `other-sans` (OpenSSL `<oid>;utf8:<value>` format), plus `protocol` and `options.enabled-protocols`/`options.ciphers`. `lifecycle.pki-mount` selects a non-default PKI mount path.
- **Certificate caching in Vault KV** (`lifecycle.store.enabled` + `store.path`): issued certificate *and private key* are stored as **versioned KV secrets** keyed by bundle name, so application restarts reuse the certificate and multiple instances of one service serve the *same* cert instead of each requesting its own. The store sets `delete-version-after` from the certificate expiry for automatic cleanup. Caveat: with a shared cache path, rotation may fire per-instance — coordinate externally (staggered restarts, Zookeeper/Redis/DB lock) to avoid concurrent re-issuance.
- **Programmatic registration**: a `VaultSslBundleRegistrar` bean gets the `SslBundleRegistry`: `registry.register("my-bundle", spec -> spec.issueCertificate("testrole").sslProtocol("TLS").request(rb -> rb.commonName("www.example.com").ttl(Duration.ofDays(1))))` — the properties-based registrar is sugar over this.
- **KeyStore passphrase is random per create/update** — applications never access the `KeyStore` directly, so unlike manual setups the passphrase is not something you manage.
- **Trust bundles drive real clients**: once `spring.cloud.vault.ssl.trust-bundle.ca-root.issuer: default` is set, apply it with Spring Boot's `RestClientSsl`: `builder.apply(ssl.fromBundle("ca-root")).build()`. Trust bundles also honor `lifecycle` properties for CA refresh intervals (long CA validity ⇒ infrequent refreshes).

## Design takeaway

The shift in managed secrets/certificates: from "where do I keep a secret" to "how does a secret that keeps changing reach the code that uses it" — declaration, lifecycle, and consumer in one place. Remaining limits: connection pools and JDBC drivers decide how gracefully credentials can be hot-swapped, and **static roles** still lack better primitives in Vault.

## References

- Original article: [Managed Certificates with Spring Vault — Spring Blog](https://spring.io/blog/2026-12-10/vault-managed-certificates)
- Series part 1: [Managed Secrets Revisited — Spring Blog](https://spring.io/blog/2026-12-04/vault-managed-secrets-revisited)
- Runnable examples (Spring Vault 4.1 / Spring Cloud Vault 5.1): [spring-cloud-vault-config-samples (pki)](https://github.com/mp911de/spring-cloud-vault-config-samples/tree/430319034866376d009b4b68e250be539ec539de/spring-cloud-vault/pki), [client-certificate example](https://github.com/mp911de/spring-cloud-vault-config-samples/tree/430319034866376d009b4b68e250be539ec539de/spring-cloud-vault/client-certificate)
- Reference docs: [Spring Cloud Vault SSL Bundles](https://docs.spring.io/spring-cloud-vault/reference/ssl-bundles.html) (source of the "full bundle surface" section: property table, KV caching, `VaultSslBundleRegistrar`, `RestClientSsl`)
- Related in vault: `explanation-spring-vault-managed-secrets-rotation.md` (part 1: credential rotation)

*Source availability (2026-12-11): the spring.io origin intermittently returns 404 for this post's path although it is linked from the spring.io/blog index — confirmed 2026-12-11 04:30 as an upstream deploy/cache issue (Cloudflare-served 404, article still listed on spring.io/blog index with exact href). Re-check later. Content cross-verified against the Spring Cloud Vault reference docs and the indexed article text.*
