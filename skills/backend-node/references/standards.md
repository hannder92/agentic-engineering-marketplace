# TypeScript backend standards (Next.js / Node)

Reference checklist for server-side TypeScript: API routes, Server Actions, service/repository layers, Prisma access. Mirrors the layering pattern used in Next.js full-stack apps (route/action → service → repository → Prisma).

If a framework-specific Next.js plugin or skill is installed, defer to it for exact framework API mechanics (Server Action/Route Handler signatures, caching APIs) — this skill stays at the layering, validation, error-handling, and data-access judgment level.

## Layering

- Route handlers and Server Actions are thin: parse/validate input, call a service, map the result to a response. Keep business queries and persistence logic out of route files.
- Service layer holds business logic and orchestrates repositories. Services should not import `next/server` or anything web-framework-specific — they should be testable without an HTTP context.
- Keep Prisma queries in repositories or the project's established data-access boundary. A composition root may import the client solely to construct and inject a repository; that import is not itself a persistence-layer violation.
- If the project already has an established layer (e.g. `lib/<domain>/` with a repository pattern), match its shape rather than introducing a parallel one.

## Validation

- Validate all external input (request body, query params, form data, headers used for business logic) with `zod` (or the project's existing validation library) at the boundary — before it reaches a service.
- Parse, don't just check: use the validated/parsed result downstream (`schema.parse(input)`), not the raw input with ad hoc field checks sprinkled through the function.
- Server Actions still need validation — a client-side form check is not a security boundary; the action can be called directly.

## Error handling

- Prefer explicit result modeling (discriminated unions, or a `Result<T, E>`-style helper if the project has one) for expected failure modes a caller needs to branch on (validation failure, not-found, conflict) — reserve thrown exceptions for truly unexpected/programmer-error cases.
- API routes: map domain errors to the correct HTTP status explicitly. Don't let an unhandled exception fall through to a generic 500 when the failure mode is actually a 400/404/409 the caller should be able to distinguish.
- Never leak internal error details (stack traces, DB error messages, internal file paths) in API responses. Log the detail server-side, return a safe message to the client.

## Language

Types, narrowing, errors, async, and tooling follow `typescript-standards`; schema, queries, and migrations follow `sql-standards`.

## Prisma

- Wrap multi-step writes that must succeed or fail together in `prisma.$transaction`. A partial write on a multi-model operation is a data-integrity bug, not an edge case.
- Watch for N+1: a loop calling `prisma.x.findUnique` per iteration should almost always be a single `findMany` with a `where: { id: { in: [...] } }`, or a Prisma `include`/`select` on the parent query.
- Select only the fields actually used (`select: {...}`) on hot paths or wide models, instead of fetching entire rows by default.
- Migrations are additive-first in production paths: adding a required column to an existing table needs a default or a backfill step, not a bare non-null column that breaks on the next deploy against existing rows.

## Naming

- `camelCase` for variables/functions, `PascalCase` for types/interfaces/classes/React components, and the project's existing file-naming convention — match what's already there rather than introducing a second one.
- Suffix DTOs/schemas consistently (`CreateUserInput`, `CreateUserSchema`) so the relationship between a zod schema and its inferred type is discoverable by name alone.
- Pick one convention project-wide for "this can fail and won't throw" (e.g. a `Result<T, E>` return with no special prefix, vs. a `tryX`/`safeX` naming pattern) and apply it consistently — don't mix both idioms in the same codebase.

## Concurrency

- Node is single-threaded for JS execution — a synchronous CPU-heavy operation (large JSON parse/stringify, image processing, crypto) on a hot request path blocks every other request. Move it to a worker thread (`worker_threads`) or an external job if it's non-trivial.
- Use `Promise.all`/`Promise.allSettled` for independent concurrent I/O (multiple unrelated fetches/queries) instead of sequential `await`s — but don't parallelize writes that must be ordered or that share a mutating resource.
- Concurrent writes to the same row/record are a race condition, not just a Prisma detail — use a transaction with the appropriate isolation level, or optimistic locking (a version column checked on update), for read-modify-write sequences under concurrent access.

## Auth boundaries

- Every route/action that touches user-scoped or privileged data re-checks authorization server-side — never trust a client-supplied user ID or role claim without verifying it against the session.
- Centralize the "get current session/user" logic in one helper; don't hand-roll session parsing at each call site.

## Secrets & env

- No secrets in code or committed `.env` files. Access config through the project's existing env-validation layer (e.g. a typed env schema) rather than raw `process.env.X` scattered through the codebase, if that pattern already exists.

## Observability

- Structured logger (pino, winston, or the project's existing choice) with key-value fields, not `console.log` string concatenation, on any path beyond local scratch debugging.
- Propagate a request/correlation ID (from a header or generated at the edge) through the logger context so a single request's logs are traceable.
- Redact secrets, tokens, and PII from logged payloads — don't log the full request/response body by default.

## Testing

- Jest (or the project's configured runner) for services/repositories — repositories tested against a real test database (or Testcontainers-equivalent) catch schema/query issues that mocks hide.
- Route/action-level tests should cover: happy path, validation failure, unauthorized access, and the specific error-mapping cases (404 vs 409 vs 500).

## Anti-patterns to flag in review

- Prisma queries performed inside a route handler or Server Action instead of the established data-access boundary. Wiring a repository with the client in a composition root is allowed.
- `any` introduced to make a type error go away.
- Validation done with manual `if (!body.email) throw ...` instead of a schema.
- Sensitive data (password hashes, tokens, internal IDs not meant for the client) included in an API response because the whole Prisma object was returned instead of a mapped DTO.
- A loop issuing one Prisma query per item instead of a batched query.
