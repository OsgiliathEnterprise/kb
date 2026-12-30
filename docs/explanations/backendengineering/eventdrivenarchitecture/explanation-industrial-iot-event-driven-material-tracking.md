---
title: Event-Driven Material Tracking for Uncertain Industrial IoT Data
diataxis: Explanation
domain: backend-engineering
topic: event-driven-architecture
source: DEV.to Tech News
source_url: https://dev.to/abrariqbal2002/building-an-event-driven-material-tracking-system-with-python-and-industrial-iot-3gnl
date: '2026-12-30'
keywords:
- knowledge-base
- event-driven-architecture
- backend-engineering
- explanations
---
# Event-Driven Material Tracking for Uncertain Industrial IoT Data

Industrial material tracking must handle late events, duplicates, network failures, and contradictory observations. A current-location field alone cannot represent those conditions. A better model retains movement events and separates digital observations from proof that physical motion occurred.

![Industrial IoT event reconciliation pipeline](industrial-iot-event-reconciliation.svg)

## Event model

A simplified movement event can contain:

```json
{
  "event_id": "EVT-1001",
  "transfer_id": "TR-501",
  "asset_id": "CONTAINER-025",
  "event_type": "departure",
  "location": "Warehouse-A",
  "timestamp": "2026-01-15T10:30:00Z"
}
```

`event_id` identifies duplicates, `transfer_id` groups related observations, and `asset_id` identifies the physical item. Location and timestamp describe the observation. The event timestamp must be distinguished from the time the event was received; otherwise a delayed departure can overwrite a later arrival incorrectly.

## Deduplicate without hiding conflicts

A repeated event with the same `event_id` and identical payload can be ignored. The same ID with a different payload is a conflicting record and must remain visible as a data-quality problem.

The article's Python dictionary demonstrates this distinction, but an in-memory dictionary is not sufficient for multiple processes or restarts. Production deduplication should use persistent storage and a database unique constraint, together with an explicit conflict path.

## Reconcile transfers

A transfer is not complete merely because an event arrived. A reconciliation function can match one departure and one arrival and check:

- both observations exist;
- asset IDs and transfer IDs agree;
- arrival location matches the expected destination;
- arrival timestamp is not earlier than departure timestamp;
- duplicate or conflicting events have already been resolved.

Source-based Python sketch:

```python
from datetime import datetime


def reconcile_transfer(events, expected_destination):
    departures = [e for e in events if e["event_type"] == "departure"]
    arrivals = [e for e in events if e["event_type"] == "arrival"]

    if not departures:
        return "Missing departure"
    if not arrivals:
        return "Awaiting arrival"
    if len(departures) != 1 or len(arrivals) != 1:
        return "Needs reconciliation"

    departure, arrival = departures[0], arrivals[0]
    if departure["asset_id"] != arrival["asset_id"]:
        return "Asset mismatch"
    if departure["transfer_id"] != arrival["transfer_id"]:
        return "Transfer mismatch"
    if arrival["location"] != expected_destination:
        return "Destination mismatch"
    if datetime.fromisoformat(arrival["timestamp"]) < datetime.fromisoformat(departure["timestamp"]):
        return "Timestamp conflict"
    return "Matching transfer records"
```

This sketch assumes deduplicated events and valid, timezone-aware timestamps. Matching records still do not prove physical movement.

## Place AI after a reliable event foundation

The proposed pipeline is: identification devices → sensor events → ingestion → validation and deduplication → event storage → AI-supported analysis → operational review → authorized action → outcome verification. AI can detect unusual patterns or estimate replenishment, but sensor data, recommendations, and equipment actions need separate validation and authorization boundaries.

Tests should cover repeated IDs, missing departures, wrong destinations, asset mismatches, out-of-order timestamps, network interruptions, and delayed physical confirmation. Related existing note: [Spring Kafka retries, DLT, and idempotent consumers](../../../how-to/backendengineering/eventdrivenarchitecture/howto-spring-kafka-retries-dlt-idempotency.md).

## References

- [DEV.to article: Building an Event-Driven Material Tracking System with Python and Industrial IoT](https://dev.to/abrariqbal2002/building-an-event-driven-material-tracking-system-with-python-and-industrial-iot-3gnl)
