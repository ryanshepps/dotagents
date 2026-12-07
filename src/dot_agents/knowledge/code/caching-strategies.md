---
slug: caching-strategies
categories: [architecture, scale, quality]
priority: 2
description: Choose cache write policies, eviction rules, and non-cache boundaries explicitly so caching reduces load without causing stale reads or data loss.
applies_when:
  - adding Redis or in-memory caching to a read path
  - designing cache invalidation on writes
  - debugging stale data or cache memory growth
  - deciding whether a query is worth caching
related: [premature-optimization, database-scaling-and-access-patterns]
source: https://github.com/karanpratapsingh/system-design#caching
---

# Caching Strategies

> Choose cache write policies, eviction rules, and non-cache boundaries explicitly so caching reduces load without causing stale reads or data loss.

## Key Takeaways

- **Know when not to cache.** Skip caching when data mutates frequently, access is highly random (low locality), or cache lookup latency rivals the primary store — you inherit invalidation complexity for negative gain.
- **Pick a write policy deliberately:**
  - **Write-through**: write cache and DB synchronously — strong cache consistency at the cost of higher write latency.
  - **Write-around / cache-aside**: writes go straight to DB and reads populate on miss — avoids polluting cache with write-once data, but requires invalidation on update and adds miss latency on read-after-write.
  - **Write-back**: ack after cache write and flush to DB asynchronously — highest write throughput, but **risks data loss on crash** unless replicated.
- **Caches are transient, never durable.** Assume any entry can vanish at any time; the system must recover cleanly from a cold cache without corrupting state.
- **Bound memory and staleness.** Always configure TTLs and an eviction policy matching the workload (LRU for recency bias, LFU for skewed hot keys) rather than letting cache memory grow unbounded.

## Source

Karan Pratap Singh — [System Design: Caching](https://github.com/karanpratapsingh/system-design#caching)
