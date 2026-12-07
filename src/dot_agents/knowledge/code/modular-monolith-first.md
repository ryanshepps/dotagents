---
slug: modular-monolith-first
categories: [architecture, planning]
priority: 2
description: Default to a modular monolith with strict internal boundaries — microservices solve organizational scale and fail badly when built as a shared-DB distributed monolith.
applies_when:
  - starting a new backend or service architecture
  - deciding whether to split a monolith into microservices
  - reviewing service boundaries and shared database coupling
  - diagnosing cross-service deployment lockstep
related: [conways-law, galls-law, architect-before-agent, hexagonal-architecture]
source: https://github.com/karanpratapsingh/system-design#monoliths-and-microservices
---

# Modular Monolith First

> Default to a modular monolith with strict internal boundaries — microservices solve organizational scale and fail badly when built as a shared-DB distributed monolith.

## Key Takeaways

- **Start as a modular monolith.** One deployable with cleanly separated domain modules gives you ACID transactions, fast in-process calls, and simple testing/debugging while preserving clean seams for later extraction.
- **Microservices solve an org problem, not a code-hygiene problem.** Split only when team size, deployment contention, or genuinely divergent scaling needs justify network latency, distributed failure modes, and operational overhead.
- **Beware the distributed monolith.** Separate services that share a database, depend on lockstep deploys, or chain chatty low-latency RPCs give you every cost of distribution with none of the independence.
- **Rules when you do split.** Align services to business capabilities, keep each service's data store strictly private (never share tables), communicate only over backward-compatible APIs/events, and stop forcing distributed ACID across service boundaries.

## Source

Karan Pratap Singh — [System Design: Monoliths and Microservices](https://github.com/karanpratapsingh/system-design#monoliths-and-microservices)
