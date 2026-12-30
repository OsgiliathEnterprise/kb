---
title: 'Spring for Apache Kafka: Retries, Dead-Letter Topics, and Idempotent Consumers'
diataxis: How-to Guide
domain: backend-engineering
topic: event-driven-architecture
source: DEV.to Tech News
source_url: https://dev.to/cratesium/one-bad-message-stopped-everything-event-driven-spring-boot-services-with-kafka-408h
date: 2026-12-29
keywords:
- knowledge-base
- event-driven-architecture
- backend-engineering
- how-to
---
# Spring for Apache Kafka: Retries, Dead-Letter Topics, and Idempotent Consumers

A poison message can block a Kafka partition while valid records wait behind it. The production pattern is: durable production, manual acknowledgment after processing, bounded retries with dead-letter recovery, and idempotent business effects.

![Poison message retry and dead-letter recovery flow](spring-kafka-poison-message-dlt-flow.svg)

## Producer and consumer configuration

Set these explicitly rather than relying on defaults:

```yaml
spring:
  kafka:
    producer:
      acks: all
      properties:
        enable.idempotence: true
    consumer:
      enable-auto-commit: false
      value-deserializer: org.springframework.kafka.support.serializer.ErrorHandlingDeserializer
    listener:
      ack-mode: manual
```

Also configure the delegate `JsonDeserializer` and list `spring.json.trusted.packages` explicitly; never use `*` in production. `acks=all`, idempotent production, topic replication, and `min.insync.replicas` address durability, while keys determine partition ordering. Use an order ID as the key when events for one order must remain ordered.

Check the `CompletableFuture` returned by `KafkaTemplate.send`; otherwise a failed send can be logged only indirectly or lost silently. Use a transactional outbox to avoid the database/Kafka dual-write gap.

## Manual acknowledgment and idempotent effects

With auto-commit disabled and `ack-mode: manual`, acknowledge only after the business operation succeeds. A crash before acknowledgment causes redelivery, so consumers must tolerate duplicates.

The robust pattern is a `processed_events` table with a stable event ID as primary key, written in the **same transaction** as the inventory or payment change:

```sql
CREATE TABLE processed_events (
  event_id VARCHAR(64) PRIMARY KEY,
  processed_at TIMESTAMP NOT NULL
);
```

Use a producer-generated business event ID, not the Kafka offset; republished retries can receive new offsets. If two deliveries race, the primary key and transaction rollback prevent duplicate business effects.

## Retries and dead-letter recovery

The source configures `DefaultErrorHandler` with `DeadLetterPublishingRecoverer` and `FixedBackOff(1000L, 3)`:

1. Retry transient failures up to 3 times with 1-second backoff.
2. Send validation and other non-retryable failures directly to recovery.
3. Publish failed records to `<original-topic>.DLT` with exception and offset headers.
4. Commit the offset so later records can proceed.

`ErrorHandlingDeserializer` is important because deserialization failures otherwise occur before the listener error handler can recover them. Create the DLT with at least as many partitions as the source topic when using same-partition recovery, and alert on DLT traffic with an inspection/replay procedure.

For longer delays, `@RetryableTopic` moves records through retry topics so the main partition can continue, but retried records lose their original ordering relative to new records.

## Observe and test the failure modes

Inspect lag with:

```bash
kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
  --describe --group inventory-service
```

A growing lag on one partition can indicate a poison message or hot key; growth across all partitions can indicate insufficient consumer capacity. Alert on sustained lag, not a single spike.

Test crash-before-ack, duplicate delivery, concurrent duplicates, malformed JSON, and DLT replay. A DLT is an inspection boundary, not proof that replay is safe; preserve the stable event ID during redrive.

## Related

- [[howto-idempotent-job-queue-consumers-at-least-once]] — general at-least-once consumer and ack-after-commit pattern.
- [[howto-implement-transactional-outbox-pattern]] — durable event publication.

## References

- [Original DEV.to guide](https://dev.to/cratesium/one-bad-message-stopped-everything-event-driven-spring-boot-services-with-kafka-408h)
- [Spring for Apache Kafka reference documentation](https://docs.spring.io/spring-kafka/reference/)
