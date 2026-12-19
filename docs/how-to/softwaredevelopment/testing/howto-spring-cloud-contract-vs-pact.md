---
title: 'API Contract Testing in Spring Boot: Running Spring Cloud Contract End-to-End
  and Choosing Between SCC and Pact'
diataxis: How-to Guide
domain: software-development
topic: testing
source: DEV.to Tech News (via apidog.com, Turkish original)
source_url: https://dev.to/tobiass_hoffmann/spring-bootta-api-sozlesme-testi-spring-cloud-contract-vs-pact-2g6c
date: 2026-12-19
keywords:
- knowledge-base
- testing
- software-development
- how-to
---
# API Contract Testing in Spring Boot: Spring Cloud Contract End-to-End, and When to Pick Pact

A contract is a small, versioned description of one HTTP interaction (the request a consumer sends, the response a provider must return). Both sides are tested against it, so you learn two services disagree **at build time**, without deploying either. This note records a verified end-to-end Spring Cloud Contract (SCC) run — Spring Boot 4.0.11, Spring Cloud 2025.1.6, Spring Cloud Contract 5.0.3, JDK 21 — plus the SCC-vs-Pact decision model.

## Provider side: Spring Cloud Contract

Producer-first flow: the contract lives in the **producer's repo** (YAML/Groovy/Kotlin); the Maven plugin generates a JUnit test from it (verifies the controller) and packages a **stubs jar** (WireMock mappings) for consumers.

Provider under test:

```java
@RestController
public class OrderController {
  public record Order(long id, String status, int totalCents) {}

  @GetMapping("/orders/{id}")
  public Order get(@PathVariable long id) {
    return new Order(id, "PAID", 4999);
  }
}
```

Build wiring — verifier starter in test scope plus the Maven plugin with `extensions` on. Note the gotcha: the Spring Cloud 2025.1.6 BOM did **not** supply versions for the contract artifacts, so both were pinned explicitly to `5.0.3`:

```xml
<dependency>
  <groupId>org.springframework.cloud</groupId>
  <artifactId>spring-cloud-starter-contract-verifier</artifactId>
  <version>5.0.3</version>
  <scope>test</scope>
</dependency>

<plugin>
  <groupId>org.springframework.cloud</groupId>
  <artifactId>spring-cloud-contract-maven-plugin</artifactId>
  <version>5.0.3</version>
  <extensions>true</extensions>
  <configuration>
    <testMode>MOCKMVC</testMode>
    <baseClassForTests>com.example.orders.BaseContractTest</baseClassForTests>
  </configuration>
</plugin>
```

Contract at `src/test/resources/contracts/orders/shouldReturnOrder.yml` — the `by_regex` matcher makes `status` "any uppercase string", not the literal `PAID`:

```yaml
description: Fetching order 42 returns its status and total
request:
  method: GET
  url: /orders/42
response:
  status: 200
  headers:
    Content-Type: application/json
  body:
    id: 42
    status: PAID
    totalCents: 4999
  matchers:
    body:
      - path: $.status
        type: by_regex
        value: "[A-Z]+"
```

Base class binds the generated test to the controller with standalone MockMvc (no Spring context boots):

```java
public abstract class BaseContractTest {
  @BeforeEach
  void setup() {
    RestAssuredMockMvc.standaloneSetup(new OrderController());
  }
}
```

`mvn verify` → plugin generates `target/generated-test-sources/contracts/OrdersTest.java`, Surefire reports `Tests run: 1, Failures: 0`, and the build emits `order-service-0.0.1-SNAPSHOT-stubs.jar`.

**Prove the gate works**: rename the record field `totalCents` → `total` (a typical accidental refactor) and the build fails:

```
OrdersTest.validate_shouldReturnOrder:38 » IllegalState Parsed JSON
[{"id":42,"status":"PAID","total":4999}] doesn't match the JSON path
[$[?(@.['totalCents'] == 4999)]]
```

That failure **is the point**: the producer cannot publish a rename that consumers depend on.

## Consumer side: Stub Runner

`mvn install` the stubs jar locally, then the consumer boots a WireMock server from it:

```java
@SpringBootTest
@AutoConfigureStubRunner(
    ids = "com.example:order-service:+:stubs:8090",
    stubsMode = StubsMode.LOCAL)
class OrderClientTest {
  @Test
  void readsOrderFromStub() {
    var order = new OrderClient("http://localhost:8090").find(42);
    assertThat(order.status()).isEqualTo("PAID");
    assertThat(order.totalCents()).isEqualTo(4999);
  }
}
```

- Consumer adds `spring-cloud-starter-contract-stub-runner` (test scope).
- `StubsMode.LOCAL` reads `~/.m2`; teams switch to `StubsMode.REMOTE` pointed at the artifact repository (producer CI runs `mvn deploy` so the stubs jar lands there).
- Working logs to expect: `Resolved version is [0.0.1-SNAPSHOT]`, then `Started stub server ... on port 8090 with [1] mappings`.

## Spring Cloud Contract vs Pact

|  | Spring Cloud Contract | Pact |
| --- | --- | --- |
| Who writes the contract | Producer team, in the producer repo | Consumer test, emitted as a pact file |
| Format | YAML, Groovy, Kotlin | Pact JSON built via a code DSL |
| What the consumer gets | A stubs jar + Stub Runner | A mock server from its own pact test |
| Provider check | Generated JUnit test | Pact provider verification |
| Release gate | Your own build checks | `can-i-deploy` against the Pact Broker matrix |
| Best fit | Spring shops that own the producer | Many consumers, polyglot teams |

Decision rule: **choose SCC** when the producer team is the party harmed by breaking changes and every consumer is a JVM app that can pull a jar. **Choose Pact** when consumers are in other languages, or you want each consumer to specify its own needs and a broker to decide whether a version is safe to deploy (`can-i-deploy` checks a matrix of consumer/provider versions tested against each other; the JVM library follows Pact Specification 4.0). If you pick Pact, budget for running — or subscribing to — a Pact Broker.

## Limits to remember

- Contract tests check the shape of a single interaction in isolation. Keep smoke checks against the running service and a few end-to-end tests for cross-service behavior — they are not replaced.
- SCC's producer side assumes Spring + Maven/Gradle; stubs are WireMock mappings, so non-JVM consumers need their own way to load them (not covered by the verified run).
- Pact *can* verify a Spring Boot provider — the JVM provider tooling supports it.

## References

- [Spring Boot'ta API Sözleşme Testi: Spring Cloud Contract vs Pact (DEV.to)](https://dev.to/tobiass_hoffmann/spring-bootta-api-sozlesme-testi-spring-cloud-contract-vs-pact-2g6c)
- [Pact Broker: can-i-deploy](https://docs.pact.io/pact_broker/can_i_deploy)
- [Pact JVM implementation guide](https://docs.pact.io/implementation_guides/jvm)
- [Spring Cloud Contract reference](https://cloud.spring.io/spring-cloud-contract/reference/html/)
