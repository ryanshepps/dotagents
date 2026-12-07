---
slug: async-messaging-and-backpressure
categories: [architecture, scale]
priority: 2
description: Match queues vs pub/sub to consumer semantics, bound queues with backpressure, and isolate poison messages in dead-letter queues.
applies_when:
  - offloading background jobs or slow writes
  - wiring event-driven communication between services
  - designing queue consumers and failure handling
  - mitigating traffic spikes and slow downstream consumers
related: [idempotency, resilience-patterns, rate-limiting]
source: https://github.com/karanpratapsingh/system-design#message-queues
---

# Async Messaging & Backpressure

> Match queues vs pub/sub to consumer semantics, bound queues with backpressure, and isolate poison messages in dead-letter queues.

## Key Takeaways

- **Choose the right model.** Use a **message queue** (point-to-point) to buffer work across competing workers where each job runs once. Use **pub/sub** to fan out state-change events to multiple independent subscribers without the publisher knowing them.
- **Enforce backpressure with bounded queues.** Unbounded queues spill out of memory into disk thrashing and cascading latency. Cap queue depth and reject excess load early (e.g., `503` + retry with backoff) to protect throughput for queued work.
- **Always configure a dead-letter queue (DLQ).** Route repeatedly failing messages to a DLQ for inspection so unprocessable payloads don't spin forever, waste CPU, or block healthy messages.
- **Expect at-least-once and best-effort ordering.** Most brokers trade strict ordering and deduplication for throughput. Build idempotent, order-tolerant consumers by default rather than relying on FIFO/exactly-once unless strictly required.

## Source

Karan Pratap Singh — [System Design: Message Queues & Publish-Subscribe](https://github.com/karanpratapsingh/system-design#message-queues)
