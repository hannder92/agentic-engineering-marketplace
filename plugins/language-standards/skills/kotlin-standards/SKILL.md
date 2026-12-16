---
name: kotlin-standards
description: "Kotlin language standards: null safety, data and sealed types, coroutines and Flow, Java interop, testing, tooling. Use when writing or reviewing .kt or .kts files. Pair with backend-jvm for Spring or Ktor services."
---

# Kotlin standards

Judgment calls `ktlint` cannot make. The repository's config and established patterns win over this file; Spring, Ktor, and persistence rules live in `backend-jvm`, and Java files follow `java-standards`.

## Version baseline (checked 2026-12-15)

- Read the Kotlin plugin version and `languageVersion` first. Kotlin 2.5 is the latest release.
- Stable since 2.4: context parameters, explicit backing fields, `kotlin.uuid.Uuid`.
- Still experimental: the unused-return-value checker (worth enabling in a new project), full value classes, companion extensions. Keep experimental APIs out of published interfaces.

## Null safety

- Let the type system carry nullability — `T` vs `T?` — rather than defensive null-checks everywhere. A function taking `T` should never need to check its parameter for null.
- Avoid `!!` outside of tests or contexts where nullness has just been positively established (e.g. right after a `require`/smart-cast). Every `!!` in review needs a "why is this actually safe" answer.
- Prefer `?.let { }`, `?:`, and safe-call chains over nested `if (x != null)`.
- Values from unannotated Java are platform types with no compile-time null check: give them an explicit type at the boundary, and annotate Java you own.

## Data modeling

- `data class` for value-holding types (equals/hashCode/copy for free) — but a data class with a database ID and mutable state is often really an entity, not a value.
- `sealed class`/`sealed interface` for closed sets of variants (state machines, result types, domain events) — this gets exhaustive `when` checked by the compiler, catching new cases at compile time instead of runtime.
- `@JvmInline value class UserId(val value: Long)` where mixing up two IDs is a real bug.
- Extension functions for local helpers on types you don't own; don't use them to scatter a type's core behavior across files.
- Scope functions by intent: `let` for nullables, `apply` to configure, `also` for side effects. Don't nest them.
- Expose read-only `List`/`Map`. They are views, not immutable: copy when the source can change.
- `Sequence` for long chains over large collections; plain collection operators otherwise.

## Naming

- `camelCase` for functions/properties/variables, `PascalCase` for classes/interfaces/objects, lowercase dot-separated packages, `SCREAMING_SNAKE_CASE` for `const val` constants.
- No Hungarian notation, no `I`-prefix on interfaces (`UserRepository`, not `IUserRepository`) — name the interface for its role and let a distinguishing suffix on the implementation (`UserRepositoryImpl`) carry the disambiguation, only when genuinely needed.
- Boolean properties/functions read as a predicate: `isActive`, `hasPermission`, `canEdit`.
- Test method names describe the scenario and expected outcome (backtick-syntax: `` `returns 404 when user not found`() ``) — not `test1`.

## Coroutines

- Structured concurrency: every coroutine has a scope with a defined lifetime (`viewModelScope`, `coroutineScope { }`, a request-scoped scope in a server context). No `GlobalScope.launch` — it has no lifecycle and leaks.
- `suspend` functions should not block a thread (no blocking I/O, no `Thread.sleep`) — use `withContext(Dispatchers.IO)` to move genuinely blocking calls off the default/main dispatcher, or use a non-blocking client.
- `Mutex` (kotlinx.coroutines) over `synchronized`/`ReentrantLock` when protecting state accessed from suspend functions — blocking locks inside coroutines can starve the dispatcher's thread pool.
- `runCatching` and `catch (e: Exception)` also catch `CancellationException`: rethrow it, or the parent's cancellation breaks.
- `async` only when you await a result; `supervisorScope` when one child's failure must not cancel the rest.
- Inject dispatchers so tests can replace them.
- `Flow` is cold. Expose state as a read-only `StateFlow`, and use `flowOn` for the upstream context rather than `withContext` inside `flow { }`.
- Don't mix coroutines and raw `Thread`/`ExecutorService` management in the same component without a clear reason — pick one concurrency model per layer.

## Observability

- SLF4J with parameterized logging (`log.info("user {} fetched", id)`), never string concatenation (`log.info("user " + id + " fetched")`) — parameterized calls skip string building when the log level is disabled.
- MDC is thread-bound: add `MDCContext()` to the coroutine context, or request IDs disappear after a suspension.
- Never log secrets, tokens, or full request/response bodies containing PII.

## Design

- Favor immutability: `val` over `var`, immutable collections by default, `copy` for variation.
- Minimize mutability's scope — if something must be mutable, keep the mutable window as small and as local as possible.
- Favor composition over inheritance unless the relationship is a genuine "is-a" with Liskov substitutability.
- Fail fast: validate preconditions at the start of a method (`require` for arguments, `check` for state) rather than letting invalid state propagate.

## Security

- Bind parameters in every query; never interpolate external input into SQL or JPQL with string templates.
- `SecureRandom` for tokens; never log credentials or whole principals.
- Set `kotlinx.serialization` or Jackson to accept only known types; no polymorphic deserialization of untrusted data.

## Testing

- `runTest` from `kotlinx-coroutines-test` for suspend code: virtual time, no real delays.
- JUnit as the runner. `MockK` for Kotlin (handles coroutines, extension functions, `final` classes without extra config).
- `Testcontainers` for integration tests that need a real database/broker instead of mocking the persistence layer entirely — catches SQL/schema issues mocks can't.
- Test behavior through the public API; avoid reflection-based tests that reach into private state.

## Tooling (expect these clean before merge)

```bash
./gradlew ktlintCheck detekt     # as configured in the repo
./gradlew test
```

## Flag in review

- `!!` used to silence the compiler instead of handling the null case.
- `GlobalScope.launch` or coroutines started with no owning scope.
- `lateinit` or `var` where a constructor `val` works.
- `when` with an `else` that hides a new sealed variant.
- Mutable collections exposed from a public API.
- Blocking calls (`Thread.sleep`, blocking HTTP client) inside `suspend fun` without `withContext(Dispatchers.IO)`.
