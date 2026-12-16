---
name: backend-go
description: Designs and implements Go backend services including HTTP and gRPC APIs, PostgreSQL persistence, concurrency, and observability. Use when the codebase uses Go modules, .go files, Gin, Echo, Fiber, gRPC, sqlc, pgx, or the user mentions Go backend work.
---

# Backend Go

Use for Go server-side work. Pair with `architecture` when boundaries or contracts change.

## Layout (domain-first)

```text
internal/
├── auth/          # handler, service, repository
├── billing/
└── shared/        # db, cache, logger, errors
```

Avoid `internal/handlers/` + `internal/models/` as the primary split.

## API Rules

- Preserve the project's published versioning and error contract; use `api-standards` when designing a new API.
- Validate at the boundary. Authenticate and authorize access to the specific resource or tenant before reading or mutating it.
- Add rate limits, request IDs, logging, and tracing where the endpoint's risk and deployment conventions call for them.
- Never leak stack traces or internal types to clients
- Paginate collections that can grow large. Use idempotency protection when retries could duplicate a consequential side effect.

## Concurrency

- Pass `context.Context` through call chains; honor cancellation
- No unbounded goroutines; use worker pools with backpressure
- Protect shared state with channels or sync primitives—prefer immutability
- Run `go test -race ./...` when concurrency changes

## Database

- Follow the repository's database choice; plan reversible or staged migrations when possible.
- Index filtered/sorted columns; avoid N+1 (batch or join)
- Transactions for multi-step writes; cache reads, not writes

## Testing Loop

```bash
go test ./...                    # unit
go test -tags=integration ./...  # if integration tag exists
go test -race ./...              # concurrency-sensitive changes
```

## Observability

- Structured logs: `request_id`, `user_id`, `duration_ms`
- OpenTelemetry traces on HTTP/gRPC handlers
- Metrics: request count, error rate, p95 latency

## Stop / Re-spec

- Unclear module boundaries
- Migration drops columns without backup strategy
- Missing auth on new public endpoints

## More Detail

See [references/patterns.md](references/patterns.md) for framework notes and `go-standards` for the language itself (errors, interfaces, concurrency, tooling).
