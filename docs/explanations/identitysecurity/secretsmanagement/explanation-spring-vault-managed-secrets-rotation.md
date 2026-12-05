---
title: Spring Vault Managed Secrets — Credentials in Motion and the ManagedSecret
  Pattern (4.1)
diataxis: Explanation
domain: identity-security
topic: secrets-management
source: Spring Blog
source_url: https://spring.io/blog/2026/12/04/vault-managed-secrets-revisited
date: 2026-12-05
keywords:
- knowledge-base
- secrets-management
- identity-security
- explanations
---
# Spring Vault Managed Secrets — Credentials in Motion and the ManagedSecret Pattern (4.1)

Ten years after the first Spring blog post on managing secrets with HashiCorp Vault (2016), Mark Paluch revisited the topic in December 2026. This is part one of a two-part series; it covers **credentials in motion** — how rotated Vault credentials actually reach your application's connection pool — and introduces `ManagedSecret`, the new API added in **Spring Vault 4.1**.

## Why rotating credentials breaks connection pools

Vault keeps leases alive while your application lives: on clean shutdown, leases are revoked; on crash or network loss, they expire. Vault supports two credential rotation models:

- **Dynamic roles**: Vault creates a login from a permission scheme and renews the associated lease until it expires.
- **Static roles**: Vault rotates the password of an existing user. Not tied to a lease, so consuming applications must poll or otherwise refresh.

The hard part is not rotating on the server — it is getting new credentials into your application *in time*. Cloud SDK libraries were built with rotating API keys in mind; **JDBC connection pools were not**. Pools share long-lived connections because establishing one is expensive. When Vault rotates a database credential and then revokes the old one, pooled connections still holding the old password start failing with permission errors — often first discovered in production.

HikariCP is one of the few JDBC pools that can update username/password at runtime. The pre-4.1 pattern required wiring three loosely coupled pieces together:

```java
RequestedSecret mysql = RequestedSecret.rotating("database/creds/my-mysql-role");
HikariDataSource dataSource = …;

leaseContainer.addLeaseListener(event -> {
    if (event instanceof SecretLeaseCreatedEvent created && mysql.equals(created.getSource())) {
        Map<String, Object> credentials = created.getSecrets();
        String username = (String) credentials.get("username");
        String password = (String) credentials.get("password");

        HikariConfigMXBean config = dataSource.getHikariConfigMXBean();
        config.setUsername(username);
        config.setPassword(password);

        HikariPoolMXBean pool = dataSource.getHikariPoolMXBean();
        if (pool != null) {
            pool.softEvictConnections();
        }
    }
});

leaseContainer.addRequestedSecret(mysql);
```

The problems with this arrangement, which persisted for a decade:

- No uniform way to rotate credentials.
- Only a few drivers and pools support credential rotation at all.
- No coordination of the rotation — neither Vault nor Spring knows when it is safe to switch consumers over.
- The secret declaration, the listener, and the pool live in three different places; the link between a secret and its consumer is implicit.

## ManagedSecret: declaration and consumer in one place

Spring Vault 4.1 introduces `ManagedSecret`, which combines the secret declaration with its consumer (and an optional error consumer) through a functional model. Whenever Vault creates or rotates the secret, Spring Vault invokes your lambda — no listener registration, no event-type matching:

```java
ManagedSecret managed = ManagedSecret.rotating("database/creds/my-mysql-role", secrets -> {
    secrets.as(UsernamePassword::from).applyTo((username, password) -> {
        pool.setUsername(username);
        pool.setPassword(password);

        HikariPoolMXBean pool = dataSource.getHikariPoolMXBean();
        if (pool != null) {
            pool.softEvictConnections();
        }
    });
});
```

`UsernamePassword` is an extension that ships with the API, aimed at the common case of Vault's dynamic credential engines:

```java
interface UsernamePassword {
    String getUsername();
    CharSequence getPassword();
    default void applyTo(UsernamePasswordConsumer consumer) {
        consumer.accept(getUsername(), getPassword());
    }
    static UsernamePassword from(ManagedSecret.SecretAccessor accessor) { … }
}
```

`ManagedSecret` is designed to be a natural candidate for `@Bean` methods. The full working example lives in [`CredentialRotationTests`](https://github.com/mp911de/spring-cloud-vault-config-samples/blob/06be98692a124d54c9eb11c696352a808a5a6e09/spring-cloud-vault/mysql/src/test/java/example/mysql/CredentialRotationTests.java#L127) in the spring-cloud-vault-config-samples repo.

## The startup-order trap (the gotcha to know)

When a Spring Cloud Vault-managed secret is used with a connection pool, configuration typically looks like:

```yaml
spring.config.import: vault://

spring.cloud.vault.databases.mysql:
    enabled: true
    role: my-mysql-role
```

Startup order matters:

1. Config Data imports request their secrets **early** through `SecretLeaseContainer`, because infrastructure components need credentials before anything else happens.
2. `ManagedSecret` beans register with the same `SecretLeaseContainer` **later**, during bean factory bootstrapping — by which time the initial secret has already been delivered without any `ManagedSecret` involved (Spring Vault does not cache secrets).

Consequence: a duplicate `ManagedSecret` on the same path is only notified on **rotations and errors** — which is exactly what the rotation pattern above needs. If you are missing `ManagedSecret` events, check first whether requested secret paths overlap between config data imports and your beans.

## The rotation flow at a glance

```mermaid
flowchart LR
    V[HashiCorp Vault<br/>dynamic DB secrets] -->|lease create / renew / rotate| SLC[SecretLeaseContainer]
    SLC -->|initial secret, early startup| CD[Config Data import<br/>spring.config.import: vault://]
    SLC -->|rotations + errors at runtime| MS["ManagedSecret.rotating(…) lambda"]
    MS -->|setUsername / setPassword| H[HikariCP config]
    MS -->|softEvictConnections()| P[Hikari pool<br/>old connections retired]
```

![Spring Vault managed secret rotation flow](explanation-spring-vault-managed-secrets-rotation.svg)

## What's next

Part two of the series covers **managed certificates**: encryption keys and trust material managed through Vault's PKI engine, treated as a specialized form of sensitive information with its own lifecycle.

## Related notes
- How to Manage Secret Lifecycle: Creation, Rotation, and Revocation
- How to Automate Secrets Management: Rotation and Dynamic Secrets

## References
- [Managed Secrets with Spring Vault revisited (Spring Blog, Mark Paluch, 4 Dec 2026)](https://spring.io/blog/2026/12/04/vault-managed-secrets-revisited)
- [Spring Vault credential rotation reference documentation](https://docs.spring.io/spring-vault/reference/vault/credential-rotation.html)
- [CredentialRotationTests example (spring-cloud-vault-config-samples)](https://github.com/mp911de/spring-cloud-vault-config-samples/blob/06be98692a124d54c9eb11c696352a808a5a6e09/spring-cloud-vault/mysql/src/test/java/example/mysql/CredentialRotationTests.java#L127)
- [Spring Vault issue tracker](https://github.com/spring-projects/spring-vault/issues)
