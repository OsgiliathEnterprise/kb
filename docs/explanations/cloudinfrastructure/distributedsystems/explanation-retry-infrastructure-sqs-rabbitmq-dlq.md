---
title: 'Retry Infrastructure: SQS, RabbitMQ, DLQs, and Idempotent Workers'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: DEV.to Tech News
source_url: https://dev.to/brodyvance2149/retrying-failed-jobs-infrastructure-sqs-rabbitmq-managed-queue-trade-offs-for-eu-saas-4del
date: 2026-12-22
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Retry Infrastructure: SQS, RabbitMQ, DLQs, and Idempotent Workers

A retry queue is a recovery mechanism, not an event log. Standard queues commonly provide **at-least-once delivery**, so a worker that sends a renewal email twice after a redelivery has a correctness bug even when the broker behaves correctly.

A robust design keeps an explicit idempotency key in the payload and acknowledges the message only after the downstream provider confirms acceptance. Repeated failures move the message to a dead-letter queue for inspection and controlled redrive.

```json
{
  "renewal_id": "r-1842",
  "merchant_id": "m-77",
  "deadline": "2026-12-29T18:00:00Z",
  "idempotency_key": "renewal-r-1842-v3",
  "attempt": 2
}
```

## Choosing the infrastructure

| Option | Good fit | Operational work that remains |
| --- | --- | --- |
| Amazon SQS | AWS-centered applications | IAM, metrics, redrive policy, regional recovery |
| RabbitMQ | Broker-level routing or on-prem control | Cluster capacity, quorum, disks, upgrades, backups, TLS |
| Google Cloud Pub/Sub | Independent subscribers | Delay orchestration, DLQ policy, idempotent consumers |
| Temporal | Multi-step workflows with compensation | Workflow runtime and datastore |

The article's managed-queue example uses a seven-day delayed-retry ceiling, 30-day retention, and a 256 KB message limit; those are provider-specific constraints, not universal queue properties. Longer schedules need application state plus a cron-assisted redrive. Acknowledgement semantics also differ from a replayable log: in the example, acknowledging deletes the message.

## What should page?

Page on business impact—for example, `renewal deadline passed, attempts rising, no successful send`—rather than on a green consumer dashboard alone. Include message ID, merchant ID, deadline, attempt count, and provider error so an on-call engineer can safely redrive the job. A single provider 429 should not normally wake someone overnight; a missed business deadline can.

## References

- [Original DEV.to article](https://dev.to/brodyvance2149/retrying-failed-jobs-infrastructure-sqs-rabbitmq-managed-queue-trade-offs-for-eu-saas-4del)
- [AWS SQS dead-letter queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html)
- [RabbitMQ dead-letter exchanges](https://www.rabbitmq.com/docs/dlx)
