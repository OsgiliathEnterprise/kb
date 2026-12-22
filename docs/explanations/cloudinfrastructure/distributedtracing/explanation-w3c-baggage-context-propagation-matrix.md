---
title: W3C Baggage Can Disappear While Traces Remain Complete
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-tracing
source: TheNewStack
source_url: https://thenewstack.io/context-propagation-silent-failures/
date: 2026-12-22
keywords:
- knowledge-base
- distributed-tracing
- cloud-infrastructure
- explanations
---
# W3C Baggage Can Disappear While Traces Remain Complete

Trace context and application context are different. `traceparent` and `tracestate` let a tracing backend join spans; W3C `baggage` can carry a tenant key, feature cohort, or test-routing key to downstream services. A complete trace does **not** prove that baggage survived.

W3C Trace Context and Baggage are written as HTTP header specifications. gRPC metadata maps naturally to headers, but Kafka record headers and AMQP message properties have no equivalent W3C propagation specification. OpenTelemetry messaging conventions reuse header names while leaving behavior to each implementation.

![Trace context surviving while baggage is dropped](w3c-baggage-propagation.svg)

## Asynchronous failure modes

- **Produce side:** instrumentation injects from its own send span instead of the current context, so trace headers are present but application baggage is absent.
- **Consume side:** a poll loop has no obvious point at which the message context becomes current. Some instrumentations attach the producer context as a span link but never make it current for the handler, so the handler's next outbound call carries no baggage.
- **Fresh trace:** receiving instrumentation starts a new trace and then propagates it faithfully. Dashboards look healthy while incoming baggage is gone.

The sponsored article and its contextpropagation.io matrix reported 97 results where trace context continued while baggage was lost. It also reported 61 cases of misleading fresh trace IDs, 55 of them on hops starting at Kafka or RabbitMQ consumers. Across 24 default setups, `traceparent` survived 90% of HTTP/gRPC boundaries and 52% of broker-touching boundaries; baggage survived 59% and 37% respectively.

These results are version- and library-specific. The article gives Datadog Java 1.69.1 as continuing traces across all 16 tested protocol pairs but carrying W3C baggage only HTTP-to-HTTP; support for the other pairs shipped in 1.70.0. New Relic Python 14.4.0 continued trace context across all 16 pairs but carried no W3C baggage in the tested matrix.

## Practical controls

- Seed a routing key in both `baggage` and `tracestate` at the edge when redundancy is acceptable, but do not put credentials, API keys, or PII in baggage: OpenTelemetry warns that it may be logged or sent to untrusted downstream services.
- The W3C specification requires platforms to propagate all list members only while the resulting header has **at most 64 entries and 8,192 bytes**. Above either limit, entries may be dropped; if full propagation is impossible, no partial list members should be emitted.
- Test each protocol hop on the wire; do not use a tracing dashboard as the only assertion.
- Make the consumer context current before the handler runs, and use a span link for the producer relationship where appropriate.
- Add a single-hop propagation check to CI so tracer or client upgrades fail the build.

**Disclosure:** the source is a sponsored post from Signadot, which maintains the harness. Treat the matrix as versioned research data, not a universal compatibility guarantee.

## References

- [The New Stack article](https://thenewstack.io/context-propagation-silent-failures/)
- [Context propagation results](https://contextpropagation.io/)
- [Signadot context-propagation-matrix harness](https://github.com/signadot/context-propagation-matrix)
- [W3C Baggage specification](https://www.w3.org/TR/baggage/)
- [OpenTelemetry context propagation](https://opentelemetry.io/docs/concepts/context-propagation)
- [OpenTelemetry Baggage API](https://opentelemetry.io/docs/specs/otel/baggage/api)
- [Related KB note: How to Fix Context Propagation Across gRPC and REST](../../../how-to/cloudinfrastructure/distributedtracing/howto-fix-context-propagation-grpc-rest.md)
