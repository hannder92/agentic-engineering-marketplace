---
name: java-standards
description: "Modern Java language standards: records and sealed types, null handling, exceptions, streams, virtual threads, testing, tooling. Use when writing or reviewing .java files. Pair with backend-jvm for Spring or Ktor services."
---

# Java standards

Judgment calls a formatter cannot make. The repository's config and established patterns win over this file; Spring, persistence, and layering rules live in `backend-jvm`.

## Version baseline (checked 2026-12-15)

- Read the toolchain or `release` level in the build file first. Java 25 is the current LTS; 27 is the latest feature release.
- Final, safe on 21+: records, sealed types, pattern matching for `switch`, record patterns, virtual threads, sequenced collections. Final on 25: scoped values.
- Still preview in 27: structured concurrency, primitive patterns, lazy constants. Do not put preview features in production code without an explicit decision.

## Modeling

- `record` for immutable data; validate in the compact constructor and defensively copy collections (`List.copyOf`).
- `sealed interface` plus records for closed sets of outcomes, consumed by a `switch` with no `default` so the compiler flags new variants.
- Classes are `final` unless designed for extension. Prefer composition to inheritance.
- Fields are `private final` by default. Static factories (`of`, `from`) when a constructor would be ambiguous; a builder from about four optional parameters.
- Override `equals` and `hashCode` together. JPA entities are not records, and their equality must survive persistence.
- `BigDecimal` from strings, compared with `compareTo`, for money. `java.time` for dates, with an injected `Clock`; never `Date` or `Calendar`.

## Null

- Non-null is the default; document it with JSpecify `@NullMarked` and `@Nullable` when the project has a checker.
- `Optional` only as a return type: never a field, parameter, or collection element. Return empty collections, not null.
- `Objects.requireNonNull(x, "x")` at public boundaries to fail early.

## Exceptions

- Unchecked for bugs and failures the caller cannot handle; checked only when the caller has a real recovery.
- Keep the cause when wrapping, and add which operation and which ID failed.
- Either log or rethrow, not both. Never catch `Throwable`, and never leave a catch block empty.
- After catching `InterruptedException`, restore the flag (`Thread.currentThread().interrupt()`) or rethrow.
- `try`-with-resources for everything `AutoCloseable`.

## Streams and language style

- Streams for transform and filter pipelines without side effects; a loop when there is mutation, early exit, or checked exceptions. `.toList()` returns an unmodifiable list.
- No `parallelStream()` without a measurement: it shares the common pool.
- `var` when the right side makes the type obvious. Text blocks for multi-line strings.
- `PascalCase` types, `camelCase` members, `UPPER_SNAKE` constants; no `I` prefix, and no `Impl` when a descriptive name exists.

## Concurrency

- Blocking I/O at scale: one virtual thread per task (`Executors.newVirtualThreadPerTaskExecutor()`). Do not pool them; limit access to scarce resources with a `Semaphore`.
- On 21 to 23, blocking inside `synchronized` pins the carrier thread: use `ReentrantLock` there. JDK 24 removed that limitation.
- CPU-bound work uses a fixed platform-thread pool.
- Prefer immutability, then `java.util.concurrent` types, then locks. `volatile` gives visibility, not atomicity.
- Avoid large `ThreadLocal` values with virtual threads; use scoped values on 25+.
- Every executor is closed and every blocking wait has a timeout.

## Security

- Bind parameters in SQL and JPQL. Never use native Java deserialization on external data, nor Jackson default typing.
- `SecureRandom` for tokens. Disable external entities in XML parsers.
- Normalize and check paths built from user input.

## Testing

- JUnit with AssertJ or what the repo uses; `@ParameterizedTest` for cases; names that state scenario and outcome.
- Mock only what you own, at boundaries. Use Testcontainers instead of an in-memory database that behaves differently.
- Await conditions (Awaitility); never `Thread.sleep`.

## Gates

Use the wrapper (`./gradlew check` or `./mvnw verify`), which should include the formatter (Spotless), static analysis (Error Prone, SpotBugs, or Checkstyle as configured), and tests.

## Flag in review

- `Optional.get()` without a check; `null` returned for a collection.
- Swallowed exceptions or a lost cause.
- Mutable state in a singleton or shared bean.
- `equals` without `hashCode`; `new BigDecimal(0.1)`.
- Lombok `@Data` on entities.
