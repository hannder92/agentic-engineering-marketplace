---
name: architecture
description: Use when designing system boundaries, choosing architectural patterns, planning data flows, defining service contracts, or evaluating modular monolith, microservices, or event-driven tradeoffs.
---

# Architecture

Use for system design before cross-cutting implementation. Pair with `sdd` for non-trivial features.

## Default

**Modular monolith** unless scale or team boundaries require extraction.

Consider extracting a service when a concrete need justifies the operational cost, such as:

- Distinct team ownership
- Different scaling profile (CPU vs IO vs batch)
- Hard isolation or compliance boundary

## Domain Structure

Organize by domain, not technical type:

```text
src/
├── auth/         (handler, service, repository, types)
├── billing/
└── shared/       (db, cache, logger, errors)
```

## Boundary Rules

- Modules expose a small, intentional public contract; use a language interface when substitution or boundary isolation needs one.
- Cross-domain access goes through the owning module's public contract; separate services do not read each other's private tables.
- Put shared infrastructure behind explicit ownership; avoid a growing `shared/` dumping ground.
- Prefer direct calls for a required response; choose events only after defining delivery and failure behavior.

## Contract-First

Before implementation:

1. Identify **data owner** per entity
2. Sketch API (OpenAPI/Proto) or event schema
3. Note breaking vs additive changes

## Recording a decision

A decision with real reversal cost (medium or higher, per the Tradeoff Framework below) gets written up, not just decided silently. Use `adr` to produce the actual record — it handles storage-convention detection, alternatives-considered rigor, and status/supersession tracking, so this skill doesn't maintain a second, thinner template that could drift from it. This skill's job is judging *whether* a decision warrants one; `adr`'s job is writing it.

## Event vs Direct Call

| Use events | Use direct call |
|------------|-----------------|
| Email, webhooks, audit | Request/response in same flow |
| Multiple consumers | Single consumer, needs response |
| Producer must not block | Strong consistency in one transaction |

For an event that crosses a process boundary or must stay consistent with a database write, read [references/event-delivery.md](references/event-delivery.md) before choosing the implementation.

## Observability (day one)

- Trace IDs across boundaries
- Health endpoints per deployable unit
- Shared error taxonomy
- Alert thresholds defined before prod

## Agent Rule

Map every feature to **bounded context + data owner** before writing code. If unclear, stop and clarify in spec (`sdd` spec).

## Tradeoff Framework

For each decision state: optimizes for, makes harder, reversal cost.

For cross-language layering, dependency direction, ownership, and service-split review criteria, read [references/standards.md](references/standards.md).
