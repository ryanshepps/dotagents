---
slug: idempotency
categories: [architecture, quality]
priority: 2
description: Make mutations and message consumers safe to repeat — network timeouts and at-least-once brokers guarantee duplicate deliveries.
applies_when:
  - designing write APIs or payment/order endpoints
  - building webhook or queue consumers
  - adding retry logic to state-changing operations
  - reviewing duplicate-submission bugs
related: [resilience-patterns, fallacies-of-distributed-computing, async-messaging-and-backpressure]
source: https://github.com/karanpratapsingh/system-design#idempotency
---

# Idempotency

> Make mutations and message consumers safe to repeat — network timeouts and at-least-once brokers guarantee duplicate deliveries.

## Key Takeaways

- **At-least-once + idempotency = effectively-once.** True exactly-once delivery does not exist across a network; clients timeout and retry, users double-click, and brokers redeliver. Idempotency makes retries safe.
- **Honor HTTP semantics.** `GET`, `PUT`, and `DELETE` must leave server state identical across repeats (status codes may differ, e.g., `404` on a repeated `DELETE`). Treat `POST` and relative `PATCH` (like increments) as non-idempotent.
- **Idempotency keys for non-idempotent writes.** Require a client-generated `Idempotency-Key` (UUID), claim it **atomically** (DB unique constraint or Redis `SET NX`, never read-then-write), persist the response, and replay it on duplicates.
- **Guard key edge cases.** Store a request-payload hash and reject key reuse with a different body; handle concurrent in-flight retries (`409 Conflict` or wait); set key expiry so storage stays bounded.
- **Idempotent async consumers.** Prefer natural idempotency ("set status = shipped" over "advance status"), monotonic version checks, or a deduplication table updated in the **same DB transaction** as the side effect.

## Source

Karan Pratap Singh — [System Design: Idempotency](https://github.com/karanpratapsingh/system-design#idempotency)
