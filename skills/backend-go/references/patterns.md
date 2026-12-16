# Go Backend Patterns

## Idioms

- Accept interfaces, return concrete types
- Wrap errors with `%w`; handle `errors.Is` / `errors.As`
- Keep handlers thin; business logic in services
- Use `sqlc` or repository layer—no raw SQL scattered in handlers

## Framework Defaults

| Use case | Default | Alternative |
|----------|---------|-------------|
| REST API | stdlib `net/http` or Echo | Gin if repo already uses it |
| High perf HTTP | Fiber | — |
| Internal RPC | gRPC + protobuf | — |

## Config

- 12-factor env config; never commit secrets
- Graceful shutdown: trap SIGTERM, drain connections

## Security

- Validate input with dedicated types + tags or manual checks
- Rate limit public endpoints
- Use parameterized queries only
