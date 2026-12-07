---
slug: database-scaling-and-access-patterns
categories: [architecture, scale]
priority: 2
description: Prevent ORM N+1 queries, weigh index write cost, account for replica lag, normalize before denormalizing, and treat sharding as a last resort.
applies_when:
  - designing database schemas or indexes
  - reviewing ORM or GraphQL data-fetching queries
  - introducing read replicas or materialized views
  - evaluating denormalization or database sharding
related: [caching-strategies, premature-optimization, cap-theorem]
source: https://github.com/karanpratapsingh/system-design#sql-databases
---

# Database Scaling & Access Patterns

> Prevent ORM N+1 queries, weigh index write cost, account for replica lag, normalize before denormalizing, and treat sharding as a last resort.

## Key Takeaways

- **Eliminate N+1 queries.** ORMs and GraphQL resolvers routinely issue N extra queries per parent row. Fix with joins, batched `IN` queries, or dataloaders before reaching for caching or hardware.
- **Indexes are a read/write trade-off.** Every index adds storage/memory overhead and slows inserts, updates, and deletes. Index real filter and sort paths — never speculatively on every column.
- **Normalize to 3NF by default; denormalize selectively.** Normalization prevents insert, update, and delete anomalies. Introduce denormalization or materialized views only for proven read bottlenecks, accepting write amplification and sync burden.
- **Account for replication lag.** Async read replicas offload read traffic and backups, but reads immediately after a write can return stale data; route consistency-critical reads to the primary. Multi-primary adds conflict resolution complexity.
- **Shard last.** Horizontal sharding breaks cross-shard joins and creates hotspot and rebalancing pain. Exhaust query tuning, indexing, caching, read replicas, and vertical scaling before sharding.

## Source

Karan Pratap Singh — [System Design: Databases, Replication, Indexes & Sharding](https://github.com/karanpratapsingh/system-design#sql-databases)
