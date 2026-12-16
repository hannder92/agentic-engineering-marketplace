---
name: go-standards
description: "Go language standards: packages, errors, interfaces, naming, goroutines and context, security, testing, tooling. Use when writing or reviewing .go files or go.mod. Pair with backend-go for services."
---

# Go standards

Judgment calls `gofmt` cannot make. The repository's config and established patterns win over this file; service layout, APIs, and persistence live in `backend-go`.

## Version baseline (checked 2026-12-15)

- The `go` directive in `go.mod` decides which features are allowed, not the installed toolchain. Go 1.27 is the latest release.
- `go fix ./...` (1.26+) applies modernizers for the module's version. Run it as its own change, not mixed with a feature.
- Use when the version allows: `slices`, `maps`, `min`/`max`, range over integers, `errors.AsType[E]` (1.26), `sync.WaitGroup.Go` and `testing/synctest` (1.25), `t.Context()` (1.24), `os.Root` for paths from user input (1.24).
- From `go 1.22` in `go.mod`, loop variables are per iteration: drop `x := x` copies.

## Project layout

- `cmd/<binary>/main.go` — thin entrypoints only: flag/env parsing, wiring, `Run()`. No business logic in `main`.
- `internal/` — anything not meant to be imported by other modules. Default here unless there's a concrete reason to expose a package.
- `pkg/` — only for code genuinely meant for external consumption. Don't create it "just in case."
- Package names: short, lowercase, no underscores, no stutter (`user.New()` not `user.NewUser()`). A package is a noun describing what it provides, not a dumping ground (`utils`, `common`, `helpers` are smells — ask what the package actually does).
- Avoid import cycles by design: dependencies should point inward (domain has no imports from delivery/infra layers).

## Error handling

- Wrap with context using `%w`: `fmt.Errorf("fetching user %d: %w", id, err)`. Never lose the original error — callers may need `errors.Is`/`errors.As`.
- Sentinel errors (`var ErrNotFound = errors.New(...)`) for conditions callers branch on. Custom error types when callers need structured data, not just a message.
- Check every error. A dropped error (`_ = f()` on something that can fail) needs a comment explaining why it's safe to ignore.
- No `panic` across package/API boundaries. `panic` is for programmer errors (invariant violations at init time), not for expected failure modes like "not found" or "invalid input."
- Return a value that implements `error`, not a typed nil pointer: a nil `*MyErr` stored in an `error` is not nil.
- Wrapping with `%w` exposes the inner error as API. Use `%v` when callers must not depend on it.
- Don't over-wrap: wrapping the same error at every call frame produces noise. Wrap where context is actually added (a new piece of information: which ID, which operation).

## Interfaces

- Accept interfaces, return concrete structs. Callers define the interface they need (consumer-side interfaces), not the producer.
- Keep interfaces small — 1-3 methods is the common case. `io.Reader`/`io.Writer` are the model to imitate.
- Don't create an interface for a type with exactly one implementation "for testability" unless there's a real substitution need (test double, alternate backend). Prefer testing through the concrete type when there's only one implementation.

## Naming

- MixedCaps, not underscores, for multi-word identifiers (`maxRetries`, not `max_retries`). Acronyms keep consistent casing throughout — `userID`/`ID` field, not `userId`/`Id`, per Go convention.
- Exported identifiers get a doc comment starting with the identifier's own name (`// Client wraps ...`), since `go doc`/godoc render it that way.
- Single-method interfaces named for the method, `-er` suffix (`Reader`, `Closer`, `Validator`). A multi-method interface should be named for the role it plays, not for its implementation.
- Receiver names are short (1-2 letters, derived from the type) and consistent across all methods of the same type — don't mix `func (c *Client)` and `func (client *Client)` in the same file.
- Test helper functions that fail the test take `t *testing.T` as the first parameter and call `t.Helper()`.

## Concurrency

- Every goroutine must have a clear owner and a clear termination condition. If you can't say what stops it, it's a leak.
- Propagate `context.Context` as the first parameter through call chains that can be cancelled or timed out. Don't store `context.Context` in a struct.
- Prefer channels for signaling/ownership transfer, mutexes for protecting shared state. Don't use a channel where a `sync.Mutex` is simpler.
- Always have a select-based or context-based exit path for goroutines started in a loop or from a request handler — an unbounded goroutine-per-request pattern without cancellation is a resource leak under load.
- The sender closes a channel, and only when receivers need to know.
- Don't copy a value that contains a mutex, and bound fan-out (`errgroup.SetLimit`).
- Leaks: check `/debug/pprof/goroutineleak` (1.27) or the goroutine profile.
- Use `errgroup.Group` (or explicit `sync.WaitGroup` + error channel) for fan-out/fan-in rather than ad hoc goroutine + channel juggling.

## Observability

- Structured logging (`log/slog` or the project's existing logger) with key-value fields, not formatted strings — `slog.Info("user fetched", "user_id", id)`, not `log.Printf("fetched user %d", id)`. Structured fields are what make logs queryable in production.
- Propagate a request/correlation ID through `context.Context` and include it in every log line for a request, so a single request's logs can be traced across services.
- Don't log in hot loops — log once per request/operation with the relevant outcome, not once per iteration.
- Never log secrets, tokens, or full request bodies containing PII — log identifiers, not payloads.

## Security

- Parameterized queries always — `db.QueryContext(ctx, "... WHERE id = $1", id)`, never string concatenation/`fmt.Sprintf` to build SQL with external input.
- `crypto/rand`, never `math/rand`, for anything security-sensitive (tokens, session IDs, keys) — `math/rand` is predictable and not safe for this.
- `http.DefaultClient` and a bare `http.Server` have no timeouts. Set them, and close response bodies.
- Validate and bound external input (request bodies, path/query params) before it reaches business logic — don't rely on downstream code to reject malformed input.

## Testing

- Table-driven tests are the default shape for anything with more than 2-3 cases. Subtests via `t.Run(tc.name, ...)` so failures are individually addressable.
- Test behavior, not implementation — assert on outputs/side effects a caller would observe, not internal call counts unless that's the actual contract.
- Use the standard library (`testing`, `httptest`) unless the project already depends on `testify`/`stretchr` — don't introduce a new assertion library mid-project.
- `t.Parallel()` for independent tests once the suite is large enough that serial execution is a bottleneck; never for tests sharing mutable package-level state.
- Golden files for large expected outputs; keep fixtures colocated in `testdata/`.

## Tooling (expect these to be clean before merge)

```bash
gofmt -l .          # formatting — should print nothing
go vet ./...         # suspicious constructs
golangci-lint run     # if configured — respect the project's .golangci.yml, don't relax it
go test -race ./...   # race detector on concurrent code
govulncheck ./...     # known vulnerabilities in reachable code
```

## Flag in review

- Naked returns in functions longer than a few lines (obscures what's actually returned).
- `interface{}`/`any` used to dodge type design instead of generics or a real interface.
- Global mutable state (package-level `var` that isn't a constant or a `sync.Once`-guarded singleton).
- Ignoring `defer Close()` error returns on writers where the error matters (e.g. flushing a buffered file writer).
- Appending to or returning a slice that shares its backing array with the caller's data.
- `defer` inside a long loop.
- Struct embedding used to fake inheritance rather than genuine composition/delegation.
