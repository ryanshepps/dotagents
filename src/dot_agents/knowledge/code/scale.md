---
description: Performance, concurrency, parallelization limits, network effects.
type: moc
---

# Scale

Limits on parallelization, network effects, and where adding hardware stops paying. Use when optimizing throughput or sizing concurrent systems.

## Entries (by priority)

- [[async-messaging-and-backpressure]] (p2) — Match queues vs pub/sub to consumer semantics, bound queues with backpressure, and isolate poison messages in dead-letter queues.
- [[caching-strategies]] (p2) — Choose cache write policies, eviction rules, and non-cache boundaries explicitly so caching reduces load without causing stale reads or data loss.
- [[database-scaling-and-access-patterns]] (p2) — Prevent ORM N+1 queries, weigh index write cost, account for replica lag, normalize before denormalizing, and treat sharding as a last resort.
- [[rate-limiting]] (p2) — Protect APIs and budgets with the right throttling algorithm and atomic distributed counters — naive in-memory or get-then-set limiters fail under load.
- [[resilience-patterns]] (p2) — Defensive patterns — circuit breaker, bulkhead, timeout, retry with backoff — that contain failures in distributed systems.
- [[amdahls-law]] (p3) — The speedup from parallelization is limited by the fraction of work that cannot be parallelized.
- [[gustafsons-law]] (p3) — It is possible to achieve significant speedup in parallel processing by increasing the problem size.
- [[metcalfes-law]] (p3) — The value of a network is proportional to the square of the number of users.
