---
slug: rate-limiting
categories: [architecture, scale, quality]
priority: 2
description: Protect APIs and budgets with the right throttling algorithm and atomic distributed counters — naive in-memory or get-then-set limiters fail under load.
applies_when:
  - protecting public or expensive API endpoints
  - implementing distributed rate limits across multiple nodes
  - choosing a throttling algorithm for bursty traffic
  - preventing DoS or runaway autoscaling costs
related: [resilience-patterns, async-messaging-and-backpressure]
source: https://github.com/karanpratapsingh/system-design#rate-limiting
---

# Rate Limiting

> Protect APIs and budgets with the right throttling algorithm and atomic distributed counters — naive in-memory or get-then-set limiters fail under load.

## Key Takeaways

- **Match the algorithm to traffic shape.** **Token bucket** permits controlled bursts; **leaky bucket** smooths output to a steady rate; **fixed window** is cheap but allows up to 2x bursts across window edges; **sliding window counter** blends low overhead with smooth boundaries (avoid sliding log at high volume due to per-request storage).
- **Process-local limits break behind load balancers.** Tracking counts per node lets callers multiply their quota by instance count. Centralize counters (e.g., Redis) rather than forcing sticky sessions, which hurt failover and scaling.
- **Avoid `get-then-set` race conditions.** Reading a counter, incrementing in app memory, and writing back lets concurrent requests bypass the cap. Use atomic store operations (e.g., atomic `INCR`/Lua scripts, "set-then-get") instead of coarse distributed locks that bottleneck throughput.
- **Throttle for cost as well as availability.** Rate limits cap both abuse (DoS) and accidental client loops that otherwise trigger runaway autoscaling bills.

## Source

Karan Pratap Singh — [System Design: Rate Limiting](https://github.com/karanpratapsingh/system-design#rate-limiting)
