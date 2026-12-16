# JVM Backend Patterns

## Spring Boot (default for enterprise monoliths)

- Constructor injection only; avoid field `@Autowired`
- `@ControllerAdvice` for global errors
- Slice tests: `@WebMvcTest`, `@DataJpaTest` where applicable
- OpenAPI first for public REST contracts

## Ktor (default for lightweight Kotlin services)

- Feature modules by domain
- `StatusPages` for error mapping
- `ContentNegotiation` + kotlinx.serialization or Jackson consistently

## Java / Kotlin interop

- Kotlin `null` → platform types in Java callers—document boundaries
- New shared DTOs in Kotlin if both languages consume them

## When to choose

| Factor | Spring Boot | Ktor |
|--------|-------------|------|
| Team knows Spring | ✓ | |
| Minimal footprint service | | ✓ |
| Heavy JPA ecosystem | ✓ | |
| Coroutine-first greenfield | | ✓ |

## Spring Boot conventions (where applicable)

- Constructor injection only — no field injection (`@Autowired` on a field). Constructor injection makes dependencies explicit and enables immutable, testable components.
- Layered architecture: controller (HTTP concerns only) → service (business logic) → repository (persistence). Controllers should not contain business logic; services should not know about `HttpServletRequest`/`ResponseEntity`.
- DTOs at the API boundary, entities at the persistence boundary — don't leak JPA entities directly as API responses (exposes persistence details, risks lazy-loading exceptions during serialization).
- `@Transactional` boundaries at the service layer, sized to one logical unit of work — not sprayed on every method, not wrapping unrelated operations together.

## Spring security

- Authorize at the endpoint or service (`@PreAuthorize`, security filter chain), not by hiding a link in the UI.
- Never log the full `Authentication`/principal or a request body with credentials — log the user ID.
- No polymorphic Jackson deserialization (`@JsonTypeInfo` accepting arbitrary types) on untrusted data.

## Flag in review

- Field injection (`@Autowired` on fields).
- JPA entities returned directly from `@RestController` methods.
- Business logic in the controller layer.
