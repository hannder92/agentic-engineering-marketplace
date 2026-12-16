# Architecture standards

Cross-cutting design principles, independent of language. Meant to be consulted *before* writing a new service/module (unlike `/adr`, which records a decision already made, and `pr-review`'s Architecture lens, which evaluates a diff after the fact).

## Layering & dependency direction

- Dependencies point inward: domain/business logic has zero imports from delivery (HTTP/CLI/UI) or infrastructure (DB driver, HTTP client, message broker) layers. The domain layer should compile without those dependencies present.
- Default to a ports-and-adapters (hexagonal) mental model when the project doesn't already have an established layering convention: domain defines interfaces ("ports") for what it needs; infrastructure provides implementations ("adapters"). This is what makes the domain testable without a real database/network.
- If the project already has an established layering convention, match it — don't introduce a second, competing one because it's "more correct." Consistency beats purity.

## Bounded contexts & modularity

- Model modules/services around business capabilities ("billing", "inventory", "identity"), not technical layers ("controllers", "models", "utils") applied across the whole codebase — a technical-layer split scales poorly past a small app because every feature touches every layer-folder.
- A module's public surface is intentional: what it exports is its contract, everything else is an implementation detail. Reaching into another module's internals (importing a non-exported symbol, querying its private DB tables directly) breaks the boundary and couples the two modules' internals together.
- Shared mutable state across modules (a shared cache, a shared global) is a smell — if two modules need to coordinate, that coordination should go through an explicit, owned interface.

## When to split a service

- Splitting a monolith into services has a real cost (network calls replace function calls, distributed transactions replace local ones, deployment/observability complexity multiplies). It needs a concrete reason: a genuinely different scaling profile, a different team owning it with a different release cadence, or a hard isolation requirement (compliance, blast-radius containment) — not "it feels cleaner" or "microservices are the modern way."
- Default to a modular monolith (enforced module boundaries within one deployable) until a specific, named pain point demands a split. It's far cheaper to extract a well-bounded module into a service later than to un-split a poorly-bounded distributed system.
- A split that keeps two services tightly coupled via synchronous calls and a shared database is a distributed monolith — it has all the operational cost of microservices and none of the isolation benefit. Flag this pattern specifically.

## Dependency injection & composition root

- Wire dependencies at one composition root (the application's entrypoint / bootstrap), not through a service locator or ad hoc global lookups scattered through the codebase.
- Prefer explicit constructor injection over framework "magic" wiring where the language/framework allows both — explicit wiring is what makes the dependency graph readable without running the app.

## Data ownership

- Each bounded context/service owns its data. Another service that needs that data goes through the owning service's API (or an event/replica it explicitly publishes), never by reading its database tables directly — direct cross-service DB access is one of the fastest ways to turn a service boundary into a lie.
- Within a monolith, the same principle applies at the module level: a module's tables are its own; other modules go through its repository/service interface.

## Evolvability

- Judge a design by what it costs to change later, not by how complete or "future-proof" it looks today. Premature abstraction (an interface with one implementation "for flexibility", a plugin system for a feature that will never have plugins) costs real complexity now for a flexibility need that may never materialize.
- The craft is picking the seam that's cheapest to move later, not maximizing options today. When genuinely unsure whether something will need to vary, default to the simpler, less abstracted version — it's usually cheaper to add an abstraction when the second real use case shows up than to carry one that was guessed wrong.

## Anti-patterns to flag in review

- Distributed monolith: services split apart but still tightly coupled via synchronous calls and/or a shared database.
- God module/service: one module accumulating unrelated responsibilities because it was the easiest place to add "just one more thing."
- Framework types (HTTP request/response, ORM entities, ORM-specific query builders) leaking into the domain/business-logic layer.
- Presentation layer reaching directly into the database, bypassing the service/domain layer.
- A new microservice introduced with no stated reason beyond "microservices are how we do things here."
- An abstraction (interface, plugin point, config-driven strategy) with exactly one real implementation and no concrete plan for a second.
