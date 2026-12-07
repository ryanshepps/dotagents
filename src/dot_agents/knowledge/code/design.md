---
description: Code patterns: DRY, KISS, YAGNI, SOLID, abstractions, coupling.
type: moc
---

# Design

Code-level patterns for what to abstract, what to leave concrete, and when copying beats unifying. Use when shaping a module, naming the duplication threshold, or pruning premature abstractions.

## Entries (by priority)

- [[dry-principle]] (p1) — Every piece of knowledge must have a single, unambiguous, authoritative representation.
- [[kernighans-law]] (p1) — Debugging is twice as hard as writing the code in the first place.
- [[kiss-principle]] (p1) — Designs and systems should be as simple as possible.
- [[reuse-before-build]] (p1) — Before writing custom code, walk a reuse ladder — necessity, stdlib, platform, existing dependency, one-liner — and only then build.
- [[simplicity-first]] (p1) — Write the minimum code that solves the asked problem — no speculative features, abstractions, flexibility, or defensive handling.
- [[solid-principles]] (p1) — Five main guidelines that enhance software design, making code more maintainable and scalable.
- [[yagni]] (p1) — Don't add functionality until it is necessary.
- [[agent-expedient-patterns]] (p2) — Watch for god objects, positional arrays, unsafe shared mutation, and conditional sprawl — default path when adding code under time pressure.
- [[broken-windows-theory]] (p2) — Don't leave broken windows (bad designs, wrong decisions, or poor code) unrepaired.
- [[forgiving-search]] (p2) — Search must match how users describe things, not how data is stored — substring matching is not search.
- [[hexagonal-architecture]] (p2) — Isolate domain logic from I/O by defining ports (interfaces the core needs) and adapters (implementations for DB, HTTP, queues).
- [[law-of-demeter]] (p2) — An object should only interact with its immediate friends, not strangers.
- [[law-of-leaky-abstractions]] (p2) — All non-trivial abstractions, to some degree, are leaky.
- [[no-half-built-features]] (p2) — Omit unfinished user-facing features unless explicitly asked to expose work in progress.
- [[postels-law]] (p2) — Be conservative in what you do, be liberal in what you accept from others.
- [[principle-of-least-astonishment]] (p2) — Software and interfaces should behave in a way that least surprises users and other developers.
- [[technical-debt]] (p2) — Technical Debt is everything that slows us down when developing software.
- [[teslers-law]] (p2) — Every application has an inherent amount of irreducible complexity that can only be shifted, not eliminated.
- [[lehmans-laws]] (p3) — Software that reflects the real world must evolve, and that evolution has predictable limits.
- [[realtime-client-push]] (p3) — Pick SSE for one-way server-to-client streams, WebSockets only for full-duplex or binary traffic, and long polling only as a fallback.
- [[zawinskis-law]] (p3) — Every program attempts to expand until it can read mail.
