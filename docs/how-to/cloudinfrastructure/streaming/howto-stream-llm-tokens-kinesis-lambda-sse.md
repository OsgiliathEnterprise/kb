---
title: How to Stream LLM Tokens Through Kinesis Data Streams into SSE (Claude + Lambda)
diataxis: How-to Guide
domain: cloud-infrastructure
topic: streaming
source: AWS documentation / DEV.to Tech News (source example corrected)
source_url: https://docs.aws.amazon.com/lambda/latest/dg/with-kinesis.html
date: 2026-12-31
keywords:
- knowledge-base
- streaming
- cloud-infrastructure
- how-to
---
# How to Stream LLM Tokens Through Kinesis Data Streams into SSE (Claude + Lambda)

> **Correction reviewed 2026-12-31:** a registered enhanced fan-out (EFO) consumer receives records through `SubscribeToShard` over HTTP/2. `GetRecords` and `GetShardIterator` are the shared-throughput pull API; `ConsumerARN` is not a parameter of `GetShardIterator`. The manual polling example in the original DEV.to article is therefore not a valid EFO implementation.

## Recommended architecture

1. A proxy Lambda calls Claude with streaming enabled and writes each token chunk to Kinesis as a record, partitioned by `userId` to preserve per-chat ordering.
2. Register an EFO consumer and configure a Lambda event source mapping for the Kinesis stream, or implement a direct `SubscribeToShard` consumer.
3. The consumer Lambda decodes each record and publishes the token to a **separate long-lived SSE or WebSocket connection service**.
4. The browser renders tokens on that connection.

A Lambda invoked for a Kinesis batch is stateless and cannot keep a browser's SSE response open across invocations. Use API Gateway WebSocket or another SSE-capable connection manager for delivery; do not POST data with `Content-Type: text/event-stream` and expect it to create a browser stream.

## Step 1: create the stream and register a consumer

```ts
import {
  KinesisClient,
  CreateStreamCommand,
  RegisterStreamConsumerCommand,
} from "@aws-sdk/client-kinesis";

const kinesis = new KinesisClient({ region: process.env.AWS_REGION });
const STREAM_NAME = "claude-token-stream";
const CONSUMER_NAME = "claude-lambda-consumer";

await kinesis.send(new CreateStreamCommand({
  StreamName: STREAM_NAME,
  ShardCount: 2,
}));

// Wait until the stream is ACTIVE before registering the consumer.
await kinesis.send(new RegisterStreamConsumerCommand({
  StreamARN: process.env.STREAM_ARN,
  ConsumerName: CONSUMER_NAME,
}));
```

Save the returned consumer ARN for `SubscribeToShard` or the event-source-mapping configuration.

## Step 2: produce token records

Use the Claude streaming response and buffer partial lines across network chunks before parsing each event. Write one UTF-8 record per token chunk with `PutRecord`, using `userId` as the partition key. Handle throttling with bounded exponential backoff and monitor `WriteProvisionedThroughputExceeded`.

```ts
import { KinesisClient, PutRecordCommand } from "@aws-sdk/client-kinesis";

const kinesis = new KinesisClient({ region: process.env.AWS_REGION });

async function putToken(userId: string, token: string) {
  await kinesis.send(new PutRecordCommand({
    StreamName: process.env.STREAM_NAME,
    PartitionKey: userId,
    Data: Buffer.from(token, "utf8"),
  }));
}
```

## Step 3A: consume with a Lambda event source mapping

AWS polls the stream and invokes the function with batches. Event source mappings process records **at least once**, so make forwarding idempotent using the Kinesis sequence number or another stable record identifier.

```ts
export const handler = async (event: any) => {
  for (const record of event.Records ?? []) {
    const k = record.kinesis;
    const token = Buffer.from(k.data, "base64").toString("utf8");
    await publishTokenIdempotently({
      sequenceNumber: k.sequenceNumber,
      partitionKey: k.partitionKey,
      token,
    });
  }
};
```

Configure standard shared-throughput or EFO consumption according to the [AWS Lambda Kinesis integration documentation](https://docs.aws.amazon.com/lambda/latest/dg/with-kinesis.html).

## Step 3B: consume EFO directly with SubscribeToShard

```ts
import { KinesisClient, SubscribeToShardCommand } from "@aws-sdk/client-kinesis";

const kinesis = new KinesisClient({ region: process.env.AWS_REGION });

const subscription = kinesis.subscribeToShard(new SubscribeToShardCommand({
  ConsumerARN: process.env.CONSUMER_ARN,
  ShardId: "shardId-000000000000",
  StartingPosition: { Type: "LATEST" },
}));
```

Handle the returned event stream and renew the subscription when its future completes or fails. EFO provides dedicated throughput of up to 2 MiB/s per shard; it is a push model, not a `GetRecords` polling loop.

## Delivery and failure handling

- Keep the browser connection in a separate SSE/WebSocket service and route tokens by `userId` or connection ID.
- Make consumer forwarding idempotent; retries can produce duplicate records.
- Add backpressure, timeouts, dead-letter handling, and CloudWatch metrics for throttling and forwarding failures.
- For shared-throughput `GetRecords`, use `NextShardIterator` on subsequent calls and refresh an iterator after it expires five minutes after being returned.
- An empty `GetRecords` response can require another call; it does not by itself prove that records are eventually consistent.

## References

- [AWS Lambda: Using Lambda to process records from Amazon Kinesis Data Streams](https://docs.aws.amazon.com/lambda/latest/dg/with-kinesis.html)
- [AWS Kinesis: Develop enhanced fan-out consumers with dedicated throughput](https://docs.aws.amazon.com/streams/latest/dev/enhanced-consumers.html)
- [AWS Kinesis: Develop enhanced fan-out consumers with the AWS SDK](https://docs.aws.amazon.com/streams/latest/dev/building-enhanced-consumers-api.html)
- [AWS Kinesis API: GetRecords](https://docs.aws.amazon.com/kinesis/latest/APIReference/API_GetRecords.html)
- [AWS Kinesis API: GetShardIterator](https://docs.aws.amazon.com/kinesis/latest/APIReference/API_GetShardIterator.html)
- [Original DEV.to example (superseded where it conflicts with AWS documentation)](https://dev.to/dineshgowtham/how-to-stream-claude-agent-events-with-kinesis-data-streams-explained-simply-c2o)
