---
name: backend-jvm
description: Designs and implements Java and Kotlin backend services with Spring Boot or Ktor, JPA or Exposed persistence, and JVM testing practices. Use when the codebase uses Java, Kotlin, Gradle, Maven, Spring, JPA, Ktor, coroutines, or JVM server-side changes.
---

# Backend JVM

Use for Java/Kotlin server work. Match the module's language and framework conventions; make a language change an explicit project decision.

## Layering

```text
src/main/kotlin/.../feature/
├── web/        # controller / route
├── service/    # business logic
├── repository/ # persistence
└── dto/        # API models (separate from domain when needed)
```

- Validate at API boundary (Bean Validation / custom validators)
- DTOs for external API; do not expose JPA entities directly

## Framework Routing

| Signal | Skill focus |
|--------|-------------|
| `@SpringBootApplication`, `pom.xml` Spring | Spring Boot conventions |
| `ktor-server`, Ktor plugin | Ktor + coroutines |
| Java-only legacy module | Match existing style; avoid Kotlin-only deps in that module |

See [references/patterns.md](references/patterns.md) for Spring vs Ktor rubric.

## Persistence

- Flyway/Liquibase migrations; reversible when possible
- `@Transactional` on multi-step writes; clear read-only paths
- Avoid N+1: `JOIN FETCH`, entity graphs, or DTO projections
- Never share DB between dev/staging/prod

## Kotlin Coroutines

- Use `suspend` for I/O; blocking calls off dispatcher IO
- Structured concurrency; supervisor scope for fan-out
- Do not block coroutine threads with JDBC unless using blocking bridge intentionally

## API Rules

- Preserve the project's published versioning and error contract; use `api-standards` for a new API.
- Authorize access to the specific resource or tenant server-side, beyond authenticating the caller.
- Use idempotency protection when retrying a create operation could duplicate a consequential effect.

## Testing Loop

```bash
./gradlew test                    # or: mvn test
./gradlew integrationTest         # if configured
```

Use Testcontainers for integration tests against real PostgreSQL when the repo already uses them.

## Observability

- MDC: `requestId`, `userId`
- Micrometer metrics on Spring; Ktor metrics plugin for Ktor
- Health: `/actuator/health` or Ktor health route

## Stop / Re-spec

- Entity relationship change without migration plan
- Mixing sync REST with reactive stack without team convention
- Lombok + Kotlin data classes conflict in same module

## More Detail

[references/patterns.md](references/patterns.md) for Spring/Ktor choices; `kotlin-standards` or `java-standards` for the language itself (types, nulls, errors, concurrency, tooling).
