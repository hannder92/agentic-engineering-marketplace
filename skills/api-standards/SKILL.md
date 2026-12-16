---
name: api-standards
description: "Cross-language API design standards for REST/GraphQL — resource modeling, versioning, pagination, error format, idempotency, backward compatibility. Use when designing or reviewing an API surface, or as the anchor reference when /pr-review evaluates the APIs lens."
---

# API design standards

Cross-cutting API contract conventions, independent of language/framework. Applies to REST and GraphQL surfaces alike unless noted.

## Resource modeling (REST)

- Nouns, not verbs, in URLs: `/orders`, not `/getOrders` or `/createOrder`. The HTTP method carries the verb.
- Plural resource names (`/users`, `/users/{id}`), consistent across the whole API — don't mix singular and plural conventions.
- Use HTTP methods for their actual semantics: `GET` safe and idempotent (never mutates), `PUT` idempotent (full replace), `PATCH` for partial update, `POST` for creation/non-idempotent actions (unless designed with an idempotency key, see below), `DELETE` idempotent (deleting an already-deleted resource returns success or 404, not an error about "already deleted").
- Limit nesting depth (`/orders/{id}/items`, not `/customers/{id}/orders/{id}/items/{id}/discounts`) — deep nesting couples URL structure to a specific traversal path. A flatter structure with filter query params is usually more flexible.

## Versioning

- Pick one versioning convention project-wide (URL path `/v1/...`, or a header) and apply it consistently — don't mix.
- Never break a published contract without a version bump. "Breaking" includes: removing/renaming a field, changing a field's type or meaning, changing required-ness, changing error status codes for an existing case.
- Deprecation has a stated timeline and, where the protocol supports it, a `Sunset`/`Deprecation` header — don't remove a version with no notice.

## Pagination

- Cursor-based pagination for any collection that can grow unbounded or is written to concurrently — offset/limit breaks under concurrent inserts (items shift between pages) and gets slower as the offset grows on large tables.
- One consistent pagination envelope shape across all list endpoints in the API (same field names for cursor/next-page/has-more), so clients don't need per-endpoint pagination logic.

## Error format

- One consistent error shape across every endpoint: a machine-readable code, a human-readable message, and optional field-level detail for validation errors. A client should be able to write one error-handling path for the whole API.
- Map errors to the HTTP status that actually describes them (400 malformed/invalid, 401 unauthenticated, 403 unauthorized, 404 not found, 409 conflict, 422 semantically invalid, 429 rate-limited, 5xx server fault) — don't collapse everything into 400 or 500.
- Never leak internal detail (stack traces, ORM/DB error messages, internal file paths, internal service names) in an error response. Log it server-side with a correlation ID the client can reference; return a safe message to the client.

## Idempotency

- Mutating endpoints where a retried request must not double-apply (payment charges, order creation, anything with a real-world side effect) need an idempotency key: the client supplies a key, the server ensures the same key only ever applies the operation once and returns the original result on retry.
- Document which endpoints are safe to blindly retry (naturally idempotent or idempotency-key-protected) versus which are not — a client integrating against the API needs to know this without reading the implementation.

## Backward compatibility

- Additive changes are safe within a version: new optional fields, new optional query params, new enum values (if the client is expected to handle unknown values gracefully).
- Removing a field, renaming a field, narrowing a previously-optional field to required, or changing a field's type/semantics are breaking changes — they need a version bump, not a silent deploy.
- Clients (and server-side response builders) should ignore unknown fields rather than erroring on them — this is what lets the API evolve without breaking every consumer on every addition. Don't rely on this to hide contract drift, though — additive-but-undocumented fields are still a documentation gap.

## Contract as source of truth

- Keep the OpenAPI/GraphQL schema in sync with the actual implementation — generate one from the other where tooling supports it, rather than hand-maintaining both and letting them drift. A contract that lies is worse than no contract, because consumers trust it.

## Auth & rate limiting

- One consistent authentication mechanism across the API surface (not a mix of API keys on some endpoints and sessions on others without a stated reason).
- Authentication identifies the caller; authorization checks whether that caller may read or change the requested object, tenant, or account. Apply the check server-side before returning data or making a write, including on read endpoints and background entrypoints.
- When data is scoped by owner or tenant, include that scope in the query or verify ownership before acting. Test a denied cross-user or cross-tenant request against the public endpoint.
- Rate limiting responses are consistent (`429` plus a `Retry-After` header), not a bespoke error shape per endpoint.

## GraphQL-specific

- Resolve N+1 patterns with a DataLoader-style batching layer — a naive resolver-per-field implementation re-fetches the same parent's children once per sibling.
- Set query depth/complexity limits to prevent a single malicious or accidental query from fanning out into an expensive fetch.
- Prefer nullable fields for data that can legitimately fail to resolve (a partial failure returns partial data with errors, rather than failing the whole query) — but don't make everything nullable by default; a field that's genuinely always present should be non-null so clients don't have to null-check it everywhere.

## Anti-patterns to flag in review

- Verbs in REST URLs (`/getUser`, `/createOrder`).
- Inconsistent resource pluralization or nesting depth across endpoints in the same API.
- A breaking change (field removed/renamed/retyped) shipped without a version bump.
- Offset/limit pagination on a collection known to grow large or change concurrently.
- Error responses with a different shape per endpoint (some return `{error: string}`, others `{message: string}`, others a raw stack trace).
- A payment/order-creation endpoint with no idempotency protection.
- A GraphQL API with no query depth/complexity limiting exposed publicly.
