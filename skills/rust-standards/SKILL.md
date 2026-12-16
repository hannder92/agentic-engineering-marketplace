---
name: rust-standards
description: "Idiomatic Rust standards for writing and reviewing Rust code — ownership, error handling, trait design, async, testing, tooling. Use when writing or reviewing .rs files, or as the anchor reference when /pr-review evaluates a Rust diff."
---

# Rust standards

Reference checklist for writing or reviewing Rust code. `rustfmt` owns formatting; this covers the judgment calls it can't make.

## Ownership & borrowing

- Prefer borrowing (`&T`/`&mut T`) over cloning. A `.clone()` needs a reason — crossing a thread boundary, breaking a borrow-checker deadlock that can't be restructured, or genuine need for an owned copy. Don't clone to silence the borrow checker without understanding why it complained.
- Prefer `&str` over `String` in function signatures unless ownership is actually needed; prefer `&[T]` over `&Vec<T>`.
- Use `Cow<str>` when a function sometimes needs to allocate and sometimes doesn't, instead of always allocating.
- Lifetimes should be inferred wherever possible; explicit lifetime annotations are a signal to double-check the design isn't fighting the borrow checker.

## Error handling

- Libraries: define error types with `thiserror` (`#[derive(Error)]`), one variant per distinct failure mode callers might branch on. Don't collapse everything into a single stringly-typed error.
- Binaries/applications: `anyhow::Result` at the top level is fine; convert to `anyhow::Error` at the boundary where a library's typed error stops being distinguishable value to the caller.
- No `.unwrap()`/`.expect()` on paths reachable from external input (network, file, user input, parsed config) outside of tests. `.expect("message")` is acceptable only for invariants the type system can't express, with the message stating *why* it can't fail.
- `?` propagation over manual `match` unwrapping wherever the error type already converts (via `From`).
- Don't swallow errors with `.ok()` unless the failure is genuinely inconsequential — and say why in a comment if it's non-obvious.

## Trait design

- Small, focused traits over one large trait with many default methods. Compose via multiple trait bounds (`T: Read + Seek`) rather than one god-trait.
- `impl Trait` in argument/return position when the concrete type is an implementation detail; boxed trait objects (`Box<dyn Trait>`) only when you need genuine runtime polymorphism (heterogeneous collection, plugin-style dispatch).
- Newtype pattern (`struct UserId(u64)`) over bare primitives when a value has domain meaning and mixing it up with another `u64` would be a real bug class.

## Naming

- `snake_case` for functions, variables, modules, and file names; `UpperCamelCase` for types, traits, and enum variants; `SCREAMING_SNAKE_CASE` for constants and statics. `rustfmt`/`clippy::style` catch most violations — don't fight them with `#[allow]`.
- Crate names are kebab-case on crates.io but the corresponding Rust identifier is the same name with underscores — keep the two consistent, don't let them drift.
- Getter methods don't take a `get_` prefix (`fn name(&self)`, not `fn get_name(&self)`) — this is a hard Rust convention, unlike Java/C++. `set_` prefix is fine for setters.
- Boolean-returning methods read as a question: `is_empty`, `has_next`, `can_retry`.

## Async vs. parallelism

- Async (Tokio) solves I/O-bound concurrency, not CPU-bound parallelism — a CPU-heavy computation inside an async task still blocks that task's executor thread. Use `rayon` (data parallelism over collections/iterators) or `spawn_blocking` / a dedicated thread pool for CPU-heavy work; don't expect `tokio::spawn` alone to parallelize computation across cores.
- Never block inside an `async fn` — no `std::thread::sleep`, no synchronous file/network I/O, no CPU-heavy loops without yielding (`tokio::task::yield_now` or `spawn_blocking`). A blocking call inside async stalls the whole executor thread.
- `tokio::spawn` for independent concurrent work; `join!`/`try_join!` for a fixed set of futures that must all complete; `FuturesUnordered` for a dynamic set.
- Cancellation: understand what happens when a future is dropped mid-await. If a task holds a resource that needs explicit cleanup on cancel, don't rely on `Drop` alone without checking it actually runs the intended cleanup for the async case.

## Observability

- `tracing` (not `println!`/ad hoc `log` string formatting) for structured, span-based instrumentation in anything beyond a small binary — spans capture call context automatically, which plain log lines don't.
- Don't derive/rely on default `Debug`/`Display` on a struct holding a secret or token without redacting it — an accidental `{:?}` in a log statement is a common way secrets leak. Implement `Debug` manually to redact, or wrap the secret in a newtype with a redacting `Debug` impl.
- Propagate a request/correlation ID through spans so a single request's logs/traces can be followed across async task boundaries.

## Security

- Parameterized queries via `sqlx`/`diesel` bind parameters — never `format!()`/string concatenation to build SQL with external input. `sqlx`'s compile-time query checking is a reason to prefer it when the project already talks to a known-schema database.
- `cargo audit` (already in Tooling) catches known-vulnerable dependencies — run it as part of CI, not just ad hoc.
- Validate and bound external input (deserialized request bodies, CLI args, file contents) at the boundary before it reaches business logic — a `serde` deserialize succeeding doesn't mean the values are valid, only that they're well-typed.

## Testing

- `#[cfg(test)] mod tests` colocated with the code under test for unit tests; `tests/` directory for integration tests exercising the public API.
- `mockall` (or hand-written test doubles) for trait-based dependency injection in tests — don't reach for a mocking framework when a simple fake struct implementing the trait is clearer.
- Property-based tests (`proptest`/`quickcheck`) for pure functions with a large input space and an invariant that should always hold, rather than only example-based tests.

## Tooling (expect these clean before merge)

```bash
cargo fmt --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test
cargo audit          # if the project tracks it — dependency vulnerabilities
```

## `unsafe` policy

- Every `unsafe` block needs a `// SAFETY:` comment immediately above it stating the invariant that makes it sound.
- Prefer a safe wrapper exposing a safe API over sprinkling `unsafe` at call sites.
- `unsafe` to work around the borrow checker instead of restructuring ownership is almost always the wrong call — flag it.

## Anti-patterns to flag in review

- `.clone()` chains to dodge lifetime errors instead of restructuring ownership.
- `Rc<RefCell<T>>` reached for by default instead of considering whether ordinary ownership or `&mut` would work.
- Stringly-typed errors (`Err("something went wrong".to_string())`) in library code.
- `#[allow(dead_code)]` or `#[allow(warnings)]` left in instead of removing the dead code or fixing the warning.
- Manual index loops (`for i in 0..v.len() { v[i] ... }`) where an iterator adapter is clearer and avoids bounds-check duplication.
