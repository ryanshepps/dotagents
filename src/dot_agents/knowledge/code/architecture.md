---
description: Laws governing system structure, coupling, service boundaries.
type: moc
---

# Architecture

How components couple, where boundaries fall, and why organizational shape leaks into design. Reach for these when scoping services, drawing boundaries, or diagnosing coupling.

## Entries (by priority)

- [[architect-before-agent]] (p1) — Design module boundaries, data ownership, and concurrency invariants before writing code — implementation cannot invent coherent architecture.
- [[galls-law]] (p1) — A complex system that works is invariably found to have evolved from a simple system that worked.
- [[hyrums-law]] (p1) — With a sufficient number of API users, all observable behaviors of your system will be depended on by somebody.
- [[solid-principles]] (p1) — Five main guidelines that enhance software design, making code more maintainable and scalable.
- [[async-messaging-and-backpressure]] (p2) — Match queues vs pub/sub to consumer semantics, bound queues with backpressure, and isolate poison messages in dead-letter queues.
- [[caching-strategies]] (p2) — Choose cache write policies, eviction rules, and non-cache boundaries explicitly so caching reduces load without causing stale reads or data loss.
- [[conways-law]] (p2) — Organizations design systems that mirror their own communication structure. Team topology predicts system topology.
- [[database-scaling-and-access-patterns]] (p2) — Prevent ORM N+1 queries, weigh index write cost, account for replica lag, normalize before denormalizing, and treat sharding as a last resort.
- [[designing-testable-cpp-robotics]] (p2) — Design C++ and ROS 2 components with explicit seams, deterministic lifetimes, and pure decision logic so correctness can be verified without hardware.
- [[fallacies-of-distributed-computing]] (p2) — A set of eight false assumptions that new distributed system designers often make.
- [[hexagonal-architecture]] (p2) — Isolate domain logic from I/O by defining ports (interfaces the core needs) and adapters (implementations for DB, HTTP, queues).
- [[idempotency]] (p2) — Make mutations and message consumers safe to repeat — network timeouts and at-least-once brokers guarantee duplicate deliveries.
- [[keep-test-paths-out-of-production-runtime]] (p2) — Keep test and local-only execution paths out of production runtime code; mock external systems at process or protocol boundaries instead.
- [[law-of-demeter]] (p2) — An object should only interact with its immediate friends, not strangers.
- [[law-of-leaky-abstractions]] (p2) — All non-trivial abstractions, to some degree, are leaky.
- [[law-of-unintended-consequences]] (p2) — Whenever you change a complex system, expect surprise.
- [[modular-monolith-first]] (p2) — Default to a modular monolith with strict internal boundaries — microservices solve organizational scale and fail badly when built as a shared-DB distributed monolith.
- [[rate-limiting]] (p2) — Protect APIs and budgets with the right throttling algorithm and atomic distributed counters — naive in-memory or get-then-set limiters fail under load.
- [[resilience-patterns]] (p2) — Defensive patterns — circuit breaker, bulkhead, timeout, retry with backoff — that contain failures in distributed systems.
- [[sans-io]] (p2) — Separate pure logic from I/O — push computation into pure functions, let a thin shell own filesystem, network, time, and randomness.
- [[second-system-effect]] (p2) — Small, successful systems tend to be followed by overengineered, bloated replacements.
- [[teslers-law]] (p2) — Every application has an inherent amount of irreducible complexity that can only be shifted, not eliminated.
- [[c4-model]] (p3) — Four-level diagram hierarchy — Context, Container, Component, Code — for communicating software architecture at varying zoom levels.
- [[cap-theorem]] (p3) — A distributed system can guarantee only two of consistency, availability, and partition tolerance.
- [[cqrs-event-sourcing]] (p3) — CQRS splits read and write models; event sourcing stores state as an append-only log of events. Powerful, expensive — use only when justified.
- [[distributed-transactions-and-sagas]] (p3) — Coordinate multi-database writes with Sagas and compensating actions instead of blocking 2PC — or keep transactional invariants inside one database boundary.
- [[realtime-client-push]] (p3) — Pick SSE for one-way server-to-client streams, WebSockets only for full-duplex or binary traffic, and long polling only as a fallback.
- [[zawinskis-law]] (p3) — Every program attempts to expand until it can read mail.
