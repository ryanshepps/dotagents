---
slug: distributed-transactions-and-sagas
categories: [architecture, quality]
priority: 3
description: Coordinate multi-database writes with Sagas and compensating actions instead of blocking 2PC — or keep transactional invariants inside one database boundary.
applies_when:
  - updating state across multiple services or databases
  - designing rollback or compensation flows for multi-step workflows
  - evaluating two-phase commit vs Saga orchestration or choreography
  - deciding whether two entities can live in separate services
related: [idempotency, modular-monolith-first, cap-theorem]
source: https://github.com/karanpratapsingh/system-design#distributed-transactions
---

# Distributed Transactions & Sagas

> Coordinate multi-database writes with Sagas and compensating actions instead of blocking 2PC — or keep transactional invariants inside one database boundary.

## Key Takeaways

- **ACID stops at a single database.** Sequential remote writes with no rollback plan leave partial state on failure; explicitly design how multi-store mutations recover.
- **Avoid 2PC across loosely coupled services.** Two-phase commit coordinates atomic commit via prepare/commit phases, but it is a **blocking protocol** — coordinator or participant crashes hold locks and can require manual intervention.
- **Use Sagas with compensating transactions.** Break cross-service work into local transactions; if a step fails a business rule, run compensating actions to undo prior steps. Use **choreography** (events) for tiny flows and **orchestration** (explicit coordinator) once sequencing gets complex or risks cyclic dependencies.
- **Respect Saga costs.** Sagas lack cross-step isolation (other readers see intermediate states) and are hard to debug and test end-to-end. Keep strongly coupled invariants in one database whenever possible.

## Source

Karan Pratap Singh — [System Design: Distributed Transactions](https://github.com/karanpratapsingh/system-design#distributed-transactions)
