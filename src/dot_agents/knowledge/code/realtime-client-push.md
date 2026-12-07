---
slug: realtime-client-push
categories: [architecture, design]
priority: 3
description: Pick SSE for one-way server-to-client streams, WebSockets only for full-duplex or binary traffic, and long polling only as a fallback.
applies_when:
  - streaming live updates, notifications, or AI tokens to a client
  - choosing between SSE, WebSockets, and long polling
  - designing resilient client reconnect logic for realtime feeds
related: [fallacies-of-distributed-computing, resilience-patterns]
source: https://github.com/karanpratapsingh/system-design#long-polling-websockets-server-sent-events-sse
---

# Realtime Client Push

> Pick SSE for one-way server-to-client streams, WebSockets only for full-duplex or binary traffic, and long polling only as a fallback.

## Key Takeaways

- **Default to Server-Sent Events (SSE) for unidirectional push.** If only the server streams updates (notifications, job progress, feeds, token streams), SSE runs over plain HTTP, plays nicely with firewalls, and is far simpler to operate than WebSockets. Trade-offs: text-only (no binary frames) and open-connection limits.
- **Reserve WebSockets for full-duplex or binary needs.** Use WebSockets when clients and servers both send frequent messages (chat, collaborative editing, live telemetry).
- **WebSockets do not auto-recover.** Dropped connections silently break state unless you explicitly implement reconnect with backoff, heartbeats, and missed-message resync.
- **Use long polling only as a fallback.** It works almost everywhere at small scale, but repeated connection churn, turnaround latency, and ordering races across overlapping requests make it scale poorly.

## Source

Karan Pratap Singh — [System Design: Long polling, WebSockets, Server-Sent Events](https://github.com/karanpratapsingh/system-design#long-polling-websockets-server-sent-events-sse)
